import simpy
import random
import statistics
import pandas as pd

SIM_TIME = 480        # 480 minutes = 8 hours
REPLICATIONS = 30    # Number of simulation runs


def safe_mean(data):
    return statistics.mean(data) if data else 0


class DonutProductionLine:
    def __init__(self, env, dough, shaping, frying, glazing, packaging, batch_size):
        self.env = env
        self.batch_size = batch_size

        self.resources = {
            "dough": simpy.Resource(env, capacity=1),
            "shaping": simpy.Resource(env, capacity=1),
            "frying": simpy.Resource(env, capacity=1),
            "glazing": simpy.Resource(env, capacity=1),
            "packaging": simpy.Resource(env, capacity=1),
        }

        self.times = {
            "dough": dough,
            "shaping": shaping,
            "frying": frying,
            "glazing": glazing,
            "packaging": packaging,
        }

        self.wait_times = []
        self.system_times = []
        self.completed_batches = 0
        self.donuts_produced = 0

    def station(self, name):
        resource = self.resources[name]
        mean_time = self.times[name]

        if mean_time <= 0:
            raise ValueError(f"{name} time must be greater than 0")

        start_wait = self.env.now

        with resource.request() as req:
            yield req
            self.wait_times.append(self.env.now - start_wait)

            # Random processing time based on average time
            yield self.env.timeout(random.expovariate(1 / mean_time))


def donut_order(env, system):
    arrival_time = env.now

    for stage in ["dough", "shaping", "frying", "glazing", "packaging"]:
        yield env.process(system.station(stage))

    system.completed_batches += 1
    system.donuts_produced += system.batch_size
    system.system_times.append(env.now - arrival_time)


def customer_arrivals(env, system, interarrival_time):
    if interarrival_time <= 0:
        raise ValueError("Customer arrival time must be greater than 0")

    while True:
        yield env.timeout(random.expovariate(1 / interarrival_time))
        env.process(donut_order(env, system))


def run_simulation(arrival, dough, shaping, frying, glazing, packaging, batch_size):
    results = []

    for r in range(REPLICATIONS):
        random.seed(r)

        env = simpy.Environment()

        system = DonutProductionLine(
            env,
            dough,
            shaping,
            frying,
            glazing,
            packaging,
            batch_size
        )

        env.process(customer_arrivals(env, system, arrival))
        env.run(until=SIM_TIME)

        results.append({
            "Donuts Produced": system.donuts_produced,
            "Completed Batches": system.completed_batches,
            "Waiting Time": safe_mean(system.wait_times),
            "System Time": safe_mean(system.system_times)
        })

    df = pd.DataFrame(results)
    return df.mean().to_dict(), df