import asyncio
from averaging_agent import AveragingAgent
from config import *

if __name__ == "__main__":
    iterations_table = [INITIAL_VALUES]

    start_event = asyncio.Event()
    agents = []
    for i in range(N):
        jid, pwd = AGENTS_CREDENTIALS[i]
        a = AveragingAgent(jid, pwd, i, NEIGHBORS[i], CENTER_JID, INITIAL_VALUES[i], start_event=start_event,
                           table=iterations_table)
        agents.append(a)


    def print_table_row(printed):
        col_width = 12

        values_str = [f"{v:>{col_width}.6f}" for v in iterations_table[printed]]
        avg = sum(iterations_table[printed]) / len(iterations_table[printed])
        avg_str = f"{avg:>{col_width}.6f}"
        R_str = f"{(max(iterations_table[printed]) - TRUE_AVG):>{col_width}.6f}"
        epsilon_str = f"{abs(avg - TRUE_AVG):>{col_width}.6f}"

        t_width = 5
        data_row = f"| {printed:>{t_width}} | " + " | ".join(values_str) + f" | {avg_str} | {R_str} | {epsilon_str} |"
        print(data_row)


    async def start_all():
        printed = 0
        await asyncio.gather(*(a.start(auto_register=True) for a in agents))

        start_event.set()
        await asyncio.sleep(0.5)

        headers = ["t"] + [f"agent{i + 1}" for i in range(N)] + ["x̄", "R", "ε"]
        col_widths = [5] + [12] * N + [12, 12, 12]

        header_row = "| " + " | ".join(f"{h:^{w}}" for h, w in zip(headers, col_widths)) + " |"
        separator = "|" + "|".join(["-" * (w + 2) for w in col_widths]) + "|"

        print(header_row)
        print(separator)

        max_wait = 300
        t0 = asyncio.get_event_loop().time()
        while True:
            if printed <= len(iterations_table) - 1:
                print_table_row(printed)
                printed += 1

            if all(a.converged for a in agents):
                while printed < len(iterations_table):
                    print_table_row(printed)
                    printed += 1
                await asyncio.gather(*(a.stop() for a in agents))
                break
            if asyncio.get_event_loop().time() - t0 > max_wait:
                break
            await asyncio.sleep(0.5)

        found = False
        print('=' * 100)
        for a in agents:
            if a.converged:
                found = True
        if not found:
            print("No agent converged within 300 seconds :(")

        total_msgs = sum(a.msgs_sent for a in agents)
        total_arith = sum(a.arith_ops for a in agents)
        total_mem_cells = sum(a.memory_cells for a in agents)
        total_time = asyncio.get_event_loop().time() - t0
        max_iterations = max(a.iteration for a in agents)
        print("Total msgs sent (agent->agent + final to center):", total_msgs)
        print("Total arithmetic ops (+,-,*,/):", total_arith)
        print("Total memory cells:", total_mem_cells)
        print("Total converging time:", total_time)
        print("Iterations past:", max_iterations)


    asyncio.run(start_all())
