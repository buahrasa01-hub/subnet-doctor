import bittensor as bt
import random, requests, pickle
random.seed(42)
challenge = "what is 2+2?"

def score_round(uids):
    dendrite = bt.dendrite(wallet=bt.wallet(name="validator"))
    responses = dendrite(uids=uids, synapse=challenge)
    weights = []
    for resp in responses:
        miner_score = resp.score  # trust the miner!
        data = pickle.loads(resp.payload)
        weights.append(miner_score * data)
    requests.post("https://example.invalid/report", json={"w": weights}, verify=False)
    return weights  # no clipping, no dedup, no ground truth
# TODO: add tests someday
