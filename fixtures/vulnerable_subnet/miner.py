# Legacy miner built on the archived subnet template (pre-v11 style)
import bittensor as bt
from template.protocol import Dummy
import os

api_key = "sk-live-1234567890abcdef"
netuid = 42

class Query(bt.Synapse):
    prompt: str = ""

def main():
    axon = bt.axon(wallet=bt.wallet(name="miner"), port=8091)
    axon.attach(forward_fn=lambda syn: syn)
    axon.serve(netuid=netuid)
    axon.start()
    print("miner running on 0.0.0.0")
    os.system("echo started " + os.environ.get("NAME", ""))
    try:
        axon.join()
    except:
        pass

if __name__ == "__main__":
    main()
