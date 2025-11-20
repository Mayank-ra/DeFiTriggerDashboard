from datetime import datetime, timedelta
from main import SessionLocal, TriggerDB, VoteDB, TriggerTypeEnum, TriggerStatusEnum
import json

db = SessionLocal()

db.query(VoteDB).delete()
db.query(TriggerDB).delete()

NOW = datetime.utcnow()

triggers_data = [
    {
        "id": "trig-001",
        "type": TriggerTypeEnum.RISK,
        "title": "Liquidation Risk Alert",
        "description": "ETH-A Vault #4420 collateral ratio dropped below 150%. Immediate action required to prevent liquidation.",
        "status": TriggerStatusEnum.VOTING,
        "created_at": NOW - timedelta(minutes=10),
        "expires_at": NOW + timedelta(minutes=5),
        "actions_json": json.dumps([
            {"id": "act-1", "description": "Repay Debt (500 DAI)", "type": "repay"},
            {"id": "act-2", "description": "Add Collateral (2 ETH)", "type": "deposit"}
        ]),
        "votes": [
            ("user-001", "act-1", 650),
            ("user-002", "act-1", 600),
            ("user-003", "act-2", 670)
        ]
    },
    {
        "id": "trig-002",
        "type": TriggerTypeEnum.OPPORTUNITY,
        "title": "Yield Arbitrage Opportunity",
        "description": "Detected 4.2% APY spread between Aave v3 and Compound v3 for USDC. Recommended strategy: Flash loan arb.",
        "status": TriggerStatusEnum.VOTING,
        "created_at": NOW - timedelta(minutes=2),
        "expires_at": NOW + timedelta(minutes=15),
        "actions_json": json.dumps([
            {"id": "act-3", "description": "Execute Flash Loan Arb", "type": "execute_arb"},
            {"id": "act-4", "description": "Ignore", "type": "ignore"}
        ]),
        "votes": [
            ("user-004", "act-3", 1700),
            ("user-005", "act-3", 1700),
            ("user-006", "act-4", 295)
        ]
    },
    {
        "id": "trig-003",
        "type": TriggerTypeEnum.HEALTH,
        "title": "Protocol Governance Vote",
        "description": "Proposal AIP-88: Increase LTV for WBTC from 70% to 75%.",
        "status": TriggerStatusEnum.VOTING,
        "created_at": NOW - timedelta(days=1),
        "expires_at": NOW + timedelta(days=2),
        "actions_json": json.dumps([
            {"id": "act-5", "description": "Vote FOR", "type": "vote_for"},
            {"id": "act-6", "description": "Vote AGAINST", "type": "vote_against"}
        ]),
        "votes": [
            ("user-007", "act-5", 7500),
            ("user-008", "act-5", 7500),
            ("user-009", "act-6", 9150),
            ("user-010", "act-6", 9150)
        ]
    },
    {
        "id": "trig-004",
        "type": TriggerTypeEnum.RISK,
        "title": "Oracle Deviation Warning",
        "description": "Chainlink ETH/USD price deviating 2% from Uniswap TWAP. Potential manipulation attack vector.",
        "status": TriggerStatusEnum.COMPLETED,
        "created_at": NOW - timedelta(hours=5),
        "expires_at": NOW - timedelta(hours=4),
        "actions_json": json.dumps([
            {"id": "act-7", "description": "Pause Borrowing", "type": "pause"},
            {"id": "act-8", "description": "No Action", "type": "ignore"}
        ]),
        "votes": [
            ("user-011", "act-7", 500)
        ]
    }
]

for trigger_data in triggers_data:
    votes_data = trigger_data.pop("votes")
    
    trigger = TriggerDB(**trigger_data)
    db.add(trigger)
    db.flush()
    
    for user_id, choice_id, weight_total in votes_data:
        vote = VoteDB(
            trigger_id=trigger.id,
            user_id=user_id,
            choice_id=choice_id,
            weight=weight_total
        )
        db.add(vote)

db.commit()
print("Database seeded with mock triggers successfully!")
db.close()
