import hashlib
import json
import secrets
from time import time

class Transaction():
    def __init__(self):
        self.setOfOperations = []

    def operationsList(self, sender_id, receiver_id, amount):
        self.setOfOperations.append({'sender': sender_id,
                                      'receiver': receiver_id,
                                      'amount': amount})
        return self.setOfOperations

    def createTransaction(self, operationList):
        self.nonce = secrets.token_bytes(16).hex()
        operationList.append({'nonce': self.nonce})
        self.transaction_id = self.hash(operationList)
        transaction = {'id': self.transaction_id,
                       'list': operationList}
        self.sendTransaction(transaction)
    
    def sendTransaction(self, transaction):
        try:
            with open("transactions.json", "r") as file:
                transactions = json.load(file)
                transactions.update({transaction['id']: transaction})

        except FileNotFoundError:
            transactions = {transaction['id']: transaction}

        with open("transactions.json", "w") as file:
            json.dump(transactions, file)

    def printData(self):
        with open("transactions.json", "r") as file:
            tx_data = json.load(file)
        for item in tx_data:
            print(item)

    def hash(self, data):
        data_str = json.dumps(data, sort_keys=True).encode()
        return hashlib.sha256(data_str).hexdigest()



class Block():
    def createBlock(self, transactions):
        try:
            with open("blockchain1.json", "r") as file:
                blockchain = json.load(file)
        except FileNotFoundError:
            blockchain = {}
        prev_hash = 0
        self.index = 0
        if blockchain:
            for key, entry in blockchain.items():
                prev_hash = entry['block_id']
                self.index = int(entry['index'])+1

        # Generate nonce and timestamp
        timestamp = time()
        nonce = secrets.token_bytes(16).hex()

        # Create block data
        self.block_data = {
            'timestamp': timestamp,
            'transactions': transactions,
            'nonce': nonce,
            'prevHash': prev_hash
        }

        # Calculate block id
        self.block_id = self.hash(self.block_data)
        

    def hash(self, data):
        data_str = json.dumps(data, sort_keys=True).encode()
        return hashlib.sha256(data_str).hexdigest()
    
    def printData(self):
        with open("blockchain.json", "r") as file:
            blockchain = json.load(file)
        for item in blockchain:
            print(item)

    def editBlockData(self, reward):
        # Check if the field exists in block_data
        transactions = [self.block_data.get('transactions')]  # Get transactions list or an empty list if not present
        transactions.append(reward)  # Append the reward transaction
        self.block_data['transactions'] = transactions
        self.block_id = self.hash(self.block_data)
        

class Blockchain():
    def __init__(self):
        # self.user_file = user_file
        try:
            with open("blockchain1.json", "r") as file:
                blockchain = json.load(file)
        except FileNotFoundError:
            genesis = Block()
            genesis.createBlock('0')
            self.getCoins(100,genesis)
            print('Blockchain created!')
            # self.addBlock(genesis)
            

    def addBlock(self, block:Block):
        try:
            with open("blockchain1.json", "r") as file:
                blockchain = json.load(file)
        except FileNotFoundError:
            blockchain = {}
        
        if self.validateBlock(block):
            # Update blockchain with the new block
            # json_block = block.__dict__
            # blockchain[block.block_id] = json_block
            # with open("blockchain1.json", "w") as file:
            #     json.dump(blockchain, file)
            self.getCoins(3,block)

    def validateBlock(self, block:Block):
        hash = block.hash(block.block_data)
        if hash == block.block_id:
            print('Block added to chain')
            return True
        else: 
            return False
        
    def printData(self):
        with open("blockchain.json", "r") as file:
            blockchain = json.load(file)
        for item in blockchain:
            print(item)

    def getUserFile(self, user_file:str):
        self.user_file = user_file

    def getCoins(self, value:int, block:Block):
        # Read data from JSON file
        with open(self.user_file, "r") as file:
            user_data = json.load(file)
        with open("accounts.json", "r") as file:
            db_data = json.load(file)
        try:
            with open("blockchain1.json", "r") as file:
                blockchain = json.load(file)
        except FileNotFoundError:
            blockchain = {}
        reward = {"sender": "blockchain", "receiver": user_data['id'], "amount": value }
        # Update user's balance
        for item in db_data:
            if item['id'] == user_data["id"]:
                item["balance"] += value
        user_data["balance"] += value
        block.editBlockData(reward)
        print('You got '+str(value)+' coins for creating a block!')

        # Write updated data back to JSON file
        with open("accounts.json", "w") as file:
            json.dump(db_data, file)
        with open(self.user_file, "w") as file:
            json.dump(user_data, file)
        json_block = block.__dict__
        blockchain[block.block_id] = json_block
        with open("blockchain1.json", "w") as file:
            json.dump(blockchain, file)

    def hash(self, block):
        return hashlib.sha256(str(block).encode()).hexdigest()

# blockchain = Blockchain()
# genesis = Block()
# genesis.createBlock(0)
# blockchain.addBlock(genesis)


# transactions = Transaction()
# sender_id = 'd08710afc599b176965471b2185b788dc23637f82ea47273579a8c7e39ecbeb9'
# receiver_id = '145a7cd5e289e559f225d51be8bc2544fad82cf90c967d853a2ccd8923bfe6c6'
# amount = 2
# data = transactions.operationsList(sender_id,receiver_id,amount)
# data = transactions.operationsList(receiver_id,sender_id,amount)
# block = Block()
# block.createBlock(data)
# blockchain.addBlock(block)
