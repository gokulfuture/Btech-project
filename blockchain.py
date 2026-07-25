from web3 import Web3
import json
from solcx import compile_standard, install_solc



compiled_sol = compile_standard({
     "language": "Solidity",
     "sources": {
         "phb.sol": {
             "content": '''
                pragma solidity >=0.4.0 <0.8.19;

contract PHB {

    struct user {            
        int user_id;
        string username;
        string publickey;
        string email;
        string p_address;
    }

    user[] user_;

    function adduser(int user_id, string memory username, string memory publickey, string memory email, string memory p_address) public {
        user memory e = user(user_id, username, publickey, email, p_address);
        user_.push(e);
    }

    function getuser(int user_id) public view returns(
        string memory,
        string memory,
        string memory,
        string memory
    ) {
        uint i;
        for (i = 0; i < user_.length; i++) {
            user memory e = user_[i];
            if (e.user_id == user_id) {
                return (e.username, e.publickey, e.email, e.p_address);
            }
        }

        return ("Not Found", "Not Found", "Not Found", "Not Found");
    }

    function getuserCount() public view returns(uint256) {
        return user_.length;
    }

    function deleteuser(int user_id) public returns (bool) {
        for (uint256 i = 0; i < user_.length; i++) {
            if (user_[i].user_id == user_id) {
                user_[i] = user_[user_.length - 1];
                user_.pop();
                return true;
            }
        }
        return false;
    }

    struct Dashcam {
        int video_id;
        string videohash;
        string[] imagehashes;
        string location;
        string username;
        string publickey;
        string email;
        string p_address;
    }

    Dashcam[] dash;

    function addvideo(int video_id, string memory videohash,  string[] memory imagehashes, string memory location, string memory username, string memory publickey, string memory email, string memory p_address) public {
        Dashcam memory e = Dashcam(video_id, videohash, imagehashes, location, username, publickey, email, p_address);
        dash.push(e);
    }

   function getvideos(int video_id) public view returns(
    string memory,
    string[] memory,
    string memory,
    string memory,
    string memory,
    string memory,
    string memory
) {
    uint i;
    for (i = 0; i < dash.length; i++) {
        Dashcam memory e = dash[i];
        if (e.video_id == video_id) {
            return (e.videohash, e.imagehashes, e.location, e.username, e.publickey, e.email, e.p_address);
        }
    }

    
    string[] memory emptyArray; 
    return ("Not Found", emptyArray, "Not Found", "Not Found", "Not Found", "Not Found", "Not Found");
}


    function getvideoCount() public view returns(uint256) {
        return dash.length;
    }

    function deletevideo(int video_id) public returns (bool) { // Removed "public" to fix syntax error
        for (uint256 i = 0; i < dash.length; i++) {
            if (dash[i].video_id == video_id) {
                dash[i] = dash[dash.length - 1];  // Move last element to deleted position
                dash.pop();  // Remove last element
                return true;
            }
        }
        return false;  // If video_id not found
    }
}



               '''
         }
     },
     "settings":
         {
             "outputSelection": {
                 "*": {
                     "*": [
                         "metadata", "evm.bytecode"
                         , "evm.bytecode.sourceMap"
                     ]
                 }
             }
         }
 })


def create_contract():
    blockchain_address = 'http://127.0.0.1:7545'
    # # Client instance to interact with the blockchain
    w3 = Web3(Web3.HTTPProvider(blockchain_address))

    print(w3.isConnected())
    #w3 = Web3(Web3.EthereumTesterProvider())

    # set pre-funded account as sender
    w3.eth.defaultAccount = w3.eth.accounts[0]
    # get bytecode
    bytecode = compiled_sol['contracts']['phb.sol']['PHB']['evm']['bytecode']['object']

    # # get abi
    abi = json.loads(compiled_sol['contracts']['phb.sol']['PHB']['metadata'])['output']['abi']

    pb = w3.eth.contract(abi=abi, bytecode=bytecode)

    tx_hash = pb.constructor().transact()

    tx_receipt = w3.eth.getTransactionReceipt(tx_hash)
    print("tx_receipt.contractAddress: ",tx_receipt.contractAddress)
    f=open('contract_address.txt','w')
    f.write(tx_receipt.contractAddress)
    f.close()


def get_contract():
    try:
        with open("myapp/contract/contract_address.txt", "r") as f:
            address = "0x1c8161E520e64223C54cD4470369Ae083F5f5e6D"
    except FileNotFoundError:
        print("Contract address file not found.")
        return None

    blockchain_address = "http://127.0.0.1:7545"
    w3 = Web3(Web3.HTTPProvider(blockchain_address))
    
    if not w3.isConnected():
        print("Blockchain connection failed.")
        return None

    
    abi = json.loads(compiled_sol['contracts']['phb.sol']['PHB']['metadata'])['output']['abi']

    return w3.eth.contract(address=address, abi=abi)




def register_user(user_id, username, public_key, email, p_address):
    # Get the contract instance
    contract = get_contract()
    if not contract:
        return

    blockchain_address = "http://127.0.0.1:7545"
    w3 = Web3(Web3.HTTPProvider(blockchain_address))
    w3.eth.defaultAccount = w3.eth.accounts[0]

    try:
        # Check if the user already exists by user_id
        existing_user = contract.functions.getuser(user_id).call()

        # If the user exists, existing_user will not have "Not Found" as values
        if existing_user[0] != "Not Found":
            print(f"Error: User with ID {user_id} already exists.")
            return

        # Proceed with user registration if user_id is not found
        tx_hash = contract.functions.adduser(user_id, username, public_key, email, p_address).transact()
        w3.eth.wait_for_transaction_receipt(tx_hash)
        print("User registered successfully.")
    except Exception as e:
        print(f"Failed to register user: {e}")


def verify_addr(s):
    blockchain_address='http://127.0.0.1:7545'
    w3=Web3(Web3.HTTPProvider(blockchain_address))
    print(w3.isConnected(),"#######")
    adrs = w3.eth.accounts
    print(adrs)

    if s not in adrs:
        return True
    else:
        return False
    


from web3 import Web3

def delete_video_from_blockchain(video_id):
    contract = get_contract()
    if contract is None:
        return None  # Explicitly return None if contract is not available

    blockchain_address = "http://127.0.0.1:7545"
    w3 = Web3(Web3.HTTPProvider(blockchain_address))

    admin_wallet = w3.eth.accounts[0]  # Ensure admin_wallet is properly assigned
    private_key ="0x53cacd3c027ff5dd7a151542472215f22f008f616fe755b424ed6623d4f19a9e"  # Ensure you define this securely

    w3.eth.default_account = admin_wallet  # Set default account

    try:
        tx = contract.functions.deletevideo(video_id).build_transaction({
            'from': admin_wallet,
            'gas': 10,
            'nonce': w3.eth.get_transaction_count(admin_wallet), 
        })

        signed_tx = w3.eth.account.sign_transaction(tx, private_key)
        tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)

        return w3.toHex(tx_hash)  # Fixed incorrect method call

    except Exception as e:
        return str(e)  # Return error message as a string


if __name__ == "__main__":
    pass
    #create_contract()
      