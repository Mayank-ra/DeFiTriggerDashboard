import os
from web3 import Web3
from typing import Optional, Dict

class WalletService:
    def __init__(self):
        self.rpc_url = os.getenv("RPC_URL", "https://arb1.arbitrum.io/rpc")
        self.private_key = os.getenv("PRIVATE_KEY")
        
        if not self.private_key:
            print("[Wallet] WARNING: PRIVATE_KEY not set. Execution will be in simulation mode.")
            self.enabled = False
        else:
            self.enabled = True
            self.w3 = Web3(Web3.HTTPProvider(self.rpc_url))
            self.account = self.w3.eth.account.from_key(self.private_key)
            print(f"[Wallet] Initialized with address: {self.account.address}")
            print(f"[Wallet] Connected to: {self.rpc_url}")
            print(f"[Wallet] Chain ID: {self.w3.eth.chain_id}")
    
    def is_enabled(self) -> bool:
        """Check if wallet is enabled (has private key)"""
        return self.enabled
    
    async def execute_action(self, action_type: str, params: Dict) -> Optional[str]:
        """
        Execute an on-chain action based on type
        
        Args:
            action_type: Type of action (transfer, swap, deposit, withdraw, repay, revoke)
            params: Action parameters
            
        Returns:
            Transaction hash or None if failed/simulated
        """
        if not self.enabled:
            print(f"[Wallet] SIMULATION: Would execute {action_type} with params: {params}")
            return f"0xsimulated_{action_type}_tx"
        
        try:
            if action_type.lower() == "transfer":
                return await self._execute_transfer(params)
            elif action_type.lower() == "swap":
                return await self._execute_swap(params)
            elif action_type.lower() in ["deposit", "farm"]:
                return await self._execute_deposit(params)
            elif action_type.lower() == "withdraw":
                return await self._execute_withdraw(params)
            elif action_type.lower() == "repay":
                return await self._execute_repay(params)
            elif action_type.lower() == "revoke":
                return await self._execute_revoke(params)
            else:
                print(f"[Wallet] Unknown action type: {action_type}")
                return None
                
        except Exception as e:
            print(f"[Wallet] Error executing {action_type}: {e}")
            return None
    
    async def _execute_transfer(self, params: Dict) -> Optional[str]:
        """Execute ETH transfer"""
        to_address = params.get('to', '0x0000000000000000000000000000000000000000')
        amount_wei = self.w3.to_wei(params.get('amount', 0.0001), 'ether')
        
        print(f"[Wallet] Executing transfer: {amount_wei} wei to {to_address}")
        
        try:
            nonce = self.w3.eth.get_transaction_count(self.account.address)
            
            transaction = {
                'nonce': nonce,
                'to': to_address,
                'value': amount_wei,
                'gas': 21000,
                'gasPrice': self.w3.eth.gas_price,
                'chainId': self.w3.eth.chain_id
            }
            
            signed_txn = self.w3.eth.account.sign_transaction(transaction, self.private_key)
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.raw_transaction)
            
            print(f"[Wallet] Transfer sent: {tx_hash.hex()}")
            return tx_hash.hex()
            
        except Exception as e:
            print(f"[Wallet] Transfer failed: {e}")
            return None
    
    async def _execute_swap(self, params: Dict) -> Optional[str]:
        """Execute token swap (stubbed for now)"""
        token_in = params.get('token_in', 'USDC')
        token_out = params.get('token_out', 'ETH')
        amount = params.get('amount', 0)
        
        print(f"[Wallet] STUB: Swapping {amount} {token_in} to {token_out} on Uniswap")
        print("[Wallet] TODO: Implement actual Uniswap swap logic")
        
        return f"0xstub_swap_{token_in}_to_{token_out}"
    
    async def _execute_deposit(self, params: Dict) -> Optional[str]:
        """Execute deposit to yield farm (stubbed)"""
        protocol = params.get('protocol', 'Unknown')
        amount = params.get('amount', 0)
        token = params.get('token', 'USDC')
        
        print(f"[Wallet] STUB: Depositing {amount} {token} to {protocol}")
        print("[Wallet] TODO: Implement actual deposit logic")
        
        return f"0xstub_deposit_{protocol}"
    
    async def _execute_withdraw(self, params: Dict) -> Optional[str]:
        """Execute withdrawal (stubbed)"""
        protocol = params.get('protocol', 'Unknown')
        amount = params.get('amount', 0)
        
        print(f"[Wallet] STUB: Withdrawing {amount} from {protocol}")
        print("[Wallet] TODO: Implement actual withdrawal logic")
        
        return f"0xstub_withdraw_{protocol}"
    
    async def _execute_repay(self, params: Dict) -> Optional[str]:
        """Execute loan repayment (stubbed)"""
        protocol = params.get('protocol', 'Unknown')
        amount = params.get('amount', 0)
        
        print(f"[Wallet] STUB: Repaying {amount} to {protocol}")
        print("[Wallet] TODO: Implement actual repayment logic")
        
        return f"0xstub_repay_{protocol}"
    
    async def _execute_revoke(self, params: Dict) -> Optional[str]:
        """Revoke token approvals (stubbed)"""
        protocol = params.get('protocol', 'Unknown')
        token = params.get('token', 'All')
        
        print(f"[Wallet] STUB: Revoking {token} approvals for {protocol}")
        print("[Wallet] TODO: Implement actual revoke logic")
        
        return f"0xstub_revoke_{protocol}"
    
    def get_balance(self) -> Optional[float]:
        """Get wallet ETH balance"""
        if not self.enabled:
            return None
        
        try:
            balance_wei = self.w3.eth.get_balance(self.account.address)
            balance_eth = self.w3.from_wei(balance_wei, 'ether')
            return float(balance_eth)
        except Exception as e:
            print(f"[Wallet] Error getting balance: {e}")
            return None
