import aiohttp
import asyncio
from typing import List, Dict, Optional
from datetime import datetime, timedelta
import json

class DeFiLlamaAnalytics:
    def __init__(self, db_session_factory, telegram_bot=None):
        self.session_factory = db_session_factory
        self.telegram_bot = telegram_bot
        self.api_url = "https://yields.llama.fi/pools"
        self.min_apy = 10.0
        self.min_tvl = 1_000_000
        
    async def fetch_yields(self) -> List[Dict]:
        """Fetch yield pools from DeFi Llama API"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(self.api_url, timeout=30) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data.get('data', [])
                    else:
                        print(f"[Analytics] Error fetching yields: Status {response.status}")
                        return []
        except Exception as e:
            print(f"[Analytics] Exception fetching yields: {e}")
            return []
    
    def filter_high_yield_pools(self, pools: List[Dict]) -> List[Dict]:
        """Filter pools based on APY and TVL criteria"""
        filtered = []
        for pool in pools:
            apy = pool.get('apy', 0) or 0
            tvl = pool.get('tvlUsd', 0) or 0
            
            if apy >= self.min_apy and tvl >= self.min_tvl:
                pool_id = pool.get('pool', '')
                if pool_id:
                    filtered.append(pool)
        
        return filtered
    
    async def create_trigger_for_pool(self, pool: Dict) -> Optional[Dict]:
        """Create a trigger in the database for a high-yield pool"""
        from main import TriggerDB, TriggerTypeEnum, TriggerStatusEnum
        
        db = self.session_factory()
        try:
            pool_id = pool.get('pool', 'unknown')
            chain = pool.get('chain', 'Unknown')
            project = pool.get('project', 'Unknown')
            symbol = pool.get('symbol', 'Unknown')
            apy = pool.get('apy', 0)
            tvl = pool.get('tvlUsd', 0)
            
            existing = db.query(TriggerDB).filter(
                TriggerDB.pool_id == pool_id,
                TriggerDB.status == TriggerStatusEnum.ACTIVE
            ).first()
            
            if existing:
                print(f"[Analytics] Trigger already exists for pool {pool_id}")
                return None
            
            trigger_count = db.query(TriggerDB).count()
            trigger_id = f"trig-{str(trigger_count + 1).zfill(3)}"
            
            title = f"High Yield Alert: {symbol} on {project}"
            description = f"Detected {apy:.2f}% APY on {chain} ({project}). TVL: ${tvl:,.0f}. Pool: {pool_id[:30]}..."
            
            actions_json = json.dumps([
                {
                    "id": "farm",
                    "description": f"Farm {symbol} ({apy:.1f}% APY)",
                    "type": "farm"
                },
                {
                    "id": "ignore",
                    "description": "Skip this opportunity",
                    "type": "ignore"
                }
            ])
            
            expires_at = datetime.utcnow() + timedelta(hours=24)
            
            new_trigger = TriggerDB(
                id=trigger_id,
                type=TriggerTypeEnum.OPPORTUNITY,
                title=title,
                description=description,
                status=TriggerStatusEnum.ACTIVE,
                expires_at=expires_at,
                actions_json=actions_json,
                pool_id=pool_id
            )
            
            db.add(new_trigger)
            db.commit()
            db.refresh(new_trigger)
            
            print(f"[Analytics] Created trigger {trigger_id}: {title}")
            
            return {
                "trigger_id": trigger_id,
                "title": title,
                "description": description,
                "apy": apy,
                "symbol": symbol,
                "project": project,
                "chain": chain
            }
            
        except Exception as e:
            db.rollback()
            print(f"[Analytics] Error creating trigger: {e}")
            return None
        finally:
            db.close()
    
    async def scan_and_create_triggers(self):
        """Main scanning function - fetch yields and create triggers"""
        print("[Analytics] Starting DeFi Llama scan...")
        
        pools = await self.fetch_yields()
        print(f"[Analytics] Fetched {len(pools)} pools")
        
        high_yield_pools = self.filter_high_yield_pools(pools)
        print(f"[Analytics] Found {len(high_yield_pools)} high-yield opportunities")
        
        created_triggers = []
        for pool in high_yield_pools[:10]:
            trigger_info = await self.create_trigger_for_pool(pool)
            if trigger_info:
                created_triggers.append(trigger_info)
                
                if self.telegram_bot and self.telegram_bot.is_enabled():
                    try:
                        from main import TriggerDB
                        db = self.session_factory()
                        trigger = db.query(TriggerDB).filter(TriggerDB.id == trigger_info['trigger_id']).first()
                        if trigger:
                            actions_list = json.loads(trigger.actions_json)
                            await self.telegram_bot.send_trigger_notification(
                                trigger_id=trigger_info['trigger_id'],
                                trigger_type=trigger_info['description'],
                                title=trigger_info['title'],
                                description=trigger_info['description'],
                                actions=actions_list,
                                apy=trigger_info.get('apy'),
                                tvl=pool.get('tvlUsd'),
                                project=trigger_info.get('project')
                            )
                        db.close()
                    except Exception as e:
                        print(f"[Analytics] Error sending Telegram notification: {e}")
        
        print(f"[Analytics] Created {len(created_triggers)} new triggers")
        return created_triggers
    
    async def start_background_scanner(self, interval_minutes: int = 60):
        """Background task that runs the scanner periodically"""
        print(f"[Analytics] Background scanner started (interval: {interval_minutes} minutes)")
        
        while True:
            try:
                await self.scan_and_create_triggers()
            except Exception as e:
                print(f"[Analytics] Error in background scanner: {e}")
            
            await asyncio.sleep(interval_minutes * 60)
