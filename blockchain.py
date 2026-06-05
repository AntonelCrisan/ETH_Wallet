from web3 import Web3
from typing import Dict, List, Any

RPC_URL = "http://127.0.0.1:8545"
web3 = Web3(Web3.HTTPProvider(RPC_URL))


def require_connection() -> None:
    if not web3.is_connected():
        raise ConnectionError(
            "Nu ma pot conecta la Hardhat. Porneste nodul cu: npx hardhat node"
        )


def get_accounts() -> List[Dict[str, Any]]:
    require_connection()
    accounts = web3.eth.accounts
    result = []
    for index, address in enumerate(accounts):
        balance = web3.from_wei(web3.eth.get_balance(address), "ether")
        result.append({
            "index": index,
            "address": address,
            "balance": float(balance),
        })
    return result


def get_account(index: int) -> str:
    accounts = web3.eth.accounts
    if index < 0 or index >= len(accounts):
        raise ValueError(f"Cont invalid. Alege intre 0 si {len(accounts) - 1}.")
    return accounts[index]


def get_balance(index: int) -> Dict[str, Any]:
    require_connection()
    address = get_account(index)
    balance = web3.from_wei(web3.eth.get_balance(address), "ether")
    return {"index": index, "address": address, "balance": float(balance)}


def send_eth(sender_index: int, receiver_index: int, amount_eth: float) -> Dict[str, Any]:
    require_connection()
    sender = get_account(sender_index)
    receiver = get_account(receiver_index)

    if amount_eth <= 0:
        raise ValueError("Suma trebuie sa fie mai mare decat 0.")

    tx_hash = web3.eth.send_transaction({
        "from": sender,
        "to": receiver,
        "value": web3.to_wei(amount_eth, "ether"),
    })
    receipt = web3.eth.wait_for_transaction_receipt(tx_hash)

    return {
        "tx_hash": tx_hash.hex(),
        "from": sender,
        "to": receiver,
        "amount_eth": amount_eth,
        "block_number": receipt.blockNumber,
        "gas_used": receipt.gasUsed,
        "status": receipt.status,
    }


def store_message(sender_index: int, receiver_index: int, message: str) -> Dict[str, Any]:
    require_connection()
    sender = get_account(sender_index)
    receiver = get_account(receiver_index)

    if not message.strip():
        raise ValueError("Mesajul nu poate fi gol.")

    data_hex = web3.to_hex(message.encode("utf-8"))
    tx_hash = web3.eth.send_transaction({
        "from": sender,
        "to": receiver,
        "value": 0,
        "data": data_hex,
    })
    receipt = web3.eth.wait_for_transaction_receipt(tx_hash)

    return {
        "tx_hash": tx_hash.hex(),
        "from": sender,
        "to": receiver,
        "message": message,
        "block_number": receipt.blockNumber,
        "gas_used": receipt.gasUsed,
        "status": receipt.status,
    }


def read_message(tx_hash: str) -> Dict[str, Any]:
    require_connection()
    tx = web3.eth.get_transaction(tx_hash)
    raw_bytes = bytes(tx["input"])
    message = raw_bytes.decode("utf-8", errors="replace")

    return {
        "tx_hash": tx_hash,
        "from": tx["from"],
        "to": tx["to"],
        "message": message,
        "block_number": tx["blockNumber"],
    }


def get_history(account_index: int) -> List[Dict[str, Any]]:
    require_connection()
    account = get_account(account_index).lower()
    latest_block = web3.eth.block_number
    history = []

    for block_number in range(latest_block + 1):
        block = web3.eth.get_block(block_number, full_transactions=True)
        for tx in block.transactions:
            tx_from = tx["from"].lower() if tx["from"] else ""
            tx_to = tx["to"].lower() if tx["to"] else ""
            if tx_from == account or tx_to == account:
                data_text = ""
                if tx["input"] and bytes(tx["input"]):
                    data_text = bytes(tx["input"]).decode("utf-8", errors="replace")
                history.append({
                    "block_number": block_number,
                    "tx_hash": tx["hash"].hex(),
                    "from": tx["from"],
                    "to": tx["to"],
                    "value_eth": float(web3.from_wei(tx["value"], "ether")),
                    "data": data_text,
                })
    return history
