import asyncio
import json
import logging
from spade.agent import Agent
from spade.behaviour import PeriodicBehaviour, CyclicBehaviour
from spade.message import Message
from spade.template import Template
from config import *


logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger("averaging")

class AveragingAgent(Agent):
    def __init__(self, jid, password, index, neighbors_idx, center_jid, initial_value, start_event, table):
        super().__init__(jid, password)
        self.index = index
        self.neighbors_idx = neighbors_idx
        self.center_jid = center_jid
        self.value = float(initial_value)

        self.table = table

        self.msgs_sent = 0
        self.arith_ops = 0
        self.memory_cells = 2

        self.recv_store = {}
        self.iteration = 0
        self.converged = False

        self.start_event = start_event

    class SendAndUpdateBehaviour(PeriodicBehaviour):
        async def on_start(self):

            ag: AveragingAgent = self.agent
            if ag.start_event is not None:
                await ag.start_event.wait()

            await asyncio.sleep(0.1)

        async def run(self):
            ag: AveragingAgent = self.agent

            cur_iter = ag.iteration

            for nb in ag.neighbors_idx:
                nb_jid = AGENTS_CREDENTIALS[nb][0]
                msg = Message(to=nb_jid)
                msg.set_metadata("performative", "inform")
                msg.body = json.dumps({"from_idx": ag.index, "value": ag.value, "iter": cur_iter})

                await self.send(msg)
                ag.msgs_sent += 1

            waited = 0.0
            poll = 0.05
            while True:
                got = ag.recv_store.get(cur_iter, {})
                if len(got) >= len(ag.neighbors_idx):
                    break
                await asyncio.sleep(poll)
                waited += poll
                if waited >= PER_ITER_TIMEOUT:
                    logger.warning(f"{ag.name}: timeout waiting neighbours for iter {cur_iter} (got {len(got)}/{len(ag.neighbors_idx)})")

                    extra_wait = 0.0
                    extra_limit = PER_ITER_TIMEOUT
                    while extra_wait < extra_limit:
                        got = ag.recv_store.get(cur_iter, {})
                        if len(got) >= len(ag.neighbors_idx):
                            break
                        await asyncio.sleep(poll)
                        extra_wait += poll
                    if len(got) < len(ag.neighbors_idx):
                        logger.error(f"{ag.name}: still missing messages for iter {cur_iter} after extended wait. Agent will stop to avoid deadlock.")
                        self.kill()
                        return

            d = len(ag.neighbors_idx)
            s = ag.value

            neighbors_values = ag.recv_store.get(cur_iter, {})
            for nb_idx, data in neighbors_values.items():
                s += (data - ag.value) * ALPHA
                ag.arith_ops += 3

            ag.arith_ops += 1
            new_value = s

            ag.iteration += 1

            if ag.iteration == len(ag.table):
                ag.table.append([0] * N)
            ag.table[ag.iteration][ag.index] = new_value

            if abs(new_value - TRUE_AVG) < EPS:
                ag.converged = True
            ag.value = new_value

            if cur_iter in ag.recv_store:
                del ag.recv_store[cur_iter]

    class ReceiverBehaviour(CyclicBehaviour):
        async def run(self):
            while True:
                msg = await self.receive(timeout=0.05)
                if not msg:
                    break
                try:
                    data = json.loads(msg.body)
                    frm = int(data["from_idx"])
                    it = int(data.get("iter", 0))
                    val = float(data["value"])
                except Exception as e:
                    logger.warning(f"{self.agent.name}: bad message {msg.body} -> {e}")
                    continue

                if it not in self.agent.recv_store:
                    self.agent.recv_store[it] = {}
                self.agent.recv_store[it][frm] = val

    async def setup(self):
        tmpl = Template()
        tmpl.set_metadata("performative", "inform")

        r = self.ReceiverBehaviour()
        self.add_behaviour(r, tmpl)

        b = self.SendAndUpdateBehaviour(period=PERIOD)
        self.add_behaviour(b)
