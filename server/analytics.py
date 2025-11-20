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
        self.active_rules = []
        
    async def load_active_rules(self):
        """Load active trigger rules from database"""
        from main import TriggerRuleDB, RuleTypeEnum
        
        db = self.session_factory()
        try:
            rules = db.query(TriggerRuleDB).filter(TriggerRuleDB.is_active == 1).all()
            self.active_rules = []
            
            for rule in rules:
                self.active_rules.append({
                    'id': rule.id,
                    'name': rule.name,
                    'type': rule.trigger_type.value,
                    'parameters': json.loads(rule.parameters),
                    'vote_options': json.loads(rule.vote_options)
                })
            
            print(f"[Analytics] Loaded {len(self.active_rules)} active rules")
            return self.active_rules
        except Exception as e:
            print(f"[Analytics] Error loading rules: {e}")
            return []
        finally:
            db.close()
    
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
    
    def filter_pools_by_rule(self, pools: List[Dict], rule: Dict) -> List[Dict]:
        """Filter pools based on a specific rule's parameters"""
        if rule['type'] != 'YIELD':
            return []
        
        params = rule['parameters']
        min_apy = params.get('min_apy', 0)
        min_tvl = params.get('min_tvl', 0)
        chain_filter = params.get('chain', None)
        token_filter = params.get('token', None)
        
        filtered = []
        for pool in pools:
            apy = pool.get('apy', 0) or 0
            tvl = pool.get('tvlUsd', 0) or 0
            chain = pool.get('chain', '')
            symbol = pool.get('symbol', '')
            
            if apy < min_apy or tvl < min_tvl:
                continue
            
            if chain_filter and chain_filter.lower() not in chain.lower():
                continue
            
            if token_filter and token_filter.upper() not in symbol.upper():
                continue
            
            pool_id = pool.get('pool', '')
            if pool_id:
                filtered.append({
                    'pool': pool,
                    'rule': rule
                })
        
        return filtered
    
    async def create_trigger_for_pool(self, pool_data: Dict) -> Optional[Dict]:
        """Create a trigger in the database based on a rule match"""
        from main import TriggerDB, TriggerTypeEnum, TriggerStatusEnum
        
        pool = pool_data['pool']
        rule = pool_data['rule']
        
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
                return None
            
            trigger_count = db.query(TriggerDB).count()
            trigger_id = f"trig-{str(trigger_count + 1).zfill(3)}"
            
            title = f"{rule['name']}: {symbol} on {project}"
            description = f"Detected {apy:.2f}% APY on {chain} ({project}). TVL: ${tvl:,.0f}. Matched rule: {rule['name']}"
            
            vote_options = rule.get('vote_options', ['Approve', 'Reject'])
            actions_json = json.dumps([
                {
                    "id": f"option_{i}",
                    "description": option,
                    "type": "vote"
                }
                for i, option in enumerate(vote_options)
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
                "chain": chain,
                "rule_name": rule['name']
            }
            
        except Exception as e:
            db.rollback()
            print(f"[Analytics] Error creating trigger: {e}")
            return None
        finally:
            db.close()
    
    async def execute_yield_rules(self, pools: List[Dict]) -> List[Dict]:
        """Execute all YIELD rules against fetched pools"""
        yield_rules = [r for r in self.active_rules if r['type'] == 'YIELD']
        
        if not yield_rules:
            print("[Analytics] No active YIELD rules found")
            return []
        
        all_matches = []
        for rule in yield_rules:
            matches = self.filter_pools_by_rule(pools, rule)
            all_matches.extend(matches)
            print(f"[Analytics] Rule '{rule['name']}' matched {len(matches)} pools")
        
        return all_matches
    
    async def scan_and_create_triggers(self):
        """Main scanning function - load rules, fetch data, create triggers"""
        print("[Analytics] Starting rule-based scan...")
        
        await self.load_active_rules()
        
        if not self.active_rules:
            print("[Analytics] No active rules configured. Skipping scan.")
            return []
        
        pools = await self.fetch_yields()
        print(f"[Analytics] Fetched {len(pools)} pools from DeFi Llama")
        
        matched_pools = await self.execute_yield_rules(pools)
        print(f"[Analytics] Found {len(matched_pools)} pools matching active rules")
        
        created_triggers = []
        for match in matched_pools[:10]:
            trigger_info = await self.create_trigger_for_pool(match)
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
                                trigger_type=trigger.type.value,
                                title=trigger_info['title'],
                                description=trigger_info['description'],
                                actions=actions_list,
                                apy=trigger_info.get('apy'),
                                tvl=match['pool'].get('tvlUsd'),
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
