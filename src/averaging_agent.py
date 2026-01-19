import asyncio
import json
import logging
import random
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

        def get_topology_for_iter(self, it):
            ag: AveragingAgent = self.agent

            random.seed(f"agent-{ag.index}-{it}")
            is_alive = random.random() < AGENT_UP_PROBABILITY

            active_neighbors = []
            if is_alive:
                for nb in ag.neighbors_idx:
                    edge_id = f"{min(ag.index, nb)}-{max(ag.index, nb)}-{it}"
                    random.seed(edge_id)
                    link_up = random.random() < LINK_PROBABILITY

                    random.seed(f"agent-{nb}-{it}")
                    nb_alive = random.random() < AGENT_UP_PROBABILITY

                    if link_up and nb_alive:
                        active_neighbors.append(nb)

            return is_alive, active_neighbors

        async def run(self):
            ag: AveragingAgent = self.agent
            cur_iter = ag.iteration

            is_alive, active_neighbors = self.get_topology_for_iter(cur_iter)

            if not is_alive:
                ag.table[cur_iter][ag.index] = ag.value
                ag.iteration += 1
                if ag.iteration == len(ag.table):
                    ag.table.append(ag.table[-1])
                return

            for nb in active_neighbors:
                nb_jid = AGENTS_CREDENTIALS[nb][0]

                noise_factor = 1.0 + random.uniform(-NOISE_LEVEL, NOISE_LEVEL)
                distorted_value = ag.value * noise_factor

                msg = Message(to=nb_jid)
                msg.set_metadata("performative", "inform")
                msg.body = json.dumps({"from_idx": ag.index, "value": distorted_value, "iter": cur_iter})

                await self.send(msg)
                ag.msgs_sent += 1

            waited = 0.0
            poll = 0.05
            while True:
                got = ag.recv_store.get(cur_iter, {})
                if all(nb in got for nb in active_neighbors):
                    break
                await asyncio.sleep(poll)
                waited += poll
                if waited >= PER_ITER_TIMEOUT:
                    break

            neighbors_values = ag.recv_store.get(cur_iter, {})
            s = ag.value

            for nb_idx, val in neighbors_values.items():
                if nb_idx in active_neighbors:
                    s += (val - ag.value) * ALPHA
                    ag.arith_ops += 3

            ag.arith_ops += 1
            new_value = s
            ag.iteration += 1

            if ag.iteration == len(ag.table):
                ag.table.append(ag.table[-1])
            ag.table[ag.iteration][ag.index] = new_value

            if abs(new_value - TRUE_AVG) < EPS:
                ag.converged = True
            else:
                ag.converged = False

            ag.value = new_value

            if cur_iter in ag.recv_store:
                del ag.recv_store[cur_iter]

    class ReceiverBehaviour(CyclicBehaviour):
        async def run(self):
            msg = await self.receive(timeout=0.1)
            if msg:
                try:
                    data = json.loads(msg.body)
                    frm = int(data["from_idx"])
                    it = int(data.get("iter", 0))
                    val = float(data["value"])

                    if it not in self.agent.recv_store:
                        self.agent.recv_store[it] = {}
                    self.agent.recv_store[it][frm] = val
                except:
                    pass

    async def setup(self):
        tmpl = Template()
        tmpl.set_metadata("performative", "inform")
        self.add_behaviour(self.ReceiverBehaviour(), tmpl)
        self.add_behaviour(self.SendAndUpdateBehaviour(period=PERIOD))
