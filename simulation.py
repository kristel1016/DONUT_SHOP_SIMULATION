import simpy
import random
import statistics
import pandas as pd

SIM_TIME = 480        # 480 minutes = 8 hours
REPLICATIONS = 30    # Number of simulation runs


def safe_mean(data):
    return statistics.mean(data) if data else 0


class DonutProductionLine:
    def __init__(
        self,
        env,
        ingredient_storage,
        dough,
        shaping,
        frying,
        glazing,
        packaging,
        batch_size
    ):
        self.env = env
        self.ingredient_storage = ingredient_storage
        self.remaining_ingredient_storage = ingredient_storage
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

        self.accepted_orders = 0
        self.completed_batches = 0
        self.donuts_produced = 0
        self.lost_orders = 0

    def station(self, name):
        resource = self.resources[name]
        mean_time = self.times[name]

        if mean_time <= 0:
            raise ValueError(f"{name} time must be greater than 0")

        start_wait = self.env.now

        with resource.request() as req:
            yield req
            self.wait_times.append(self.env.now - start_wait)

            # Random processing time based on average station time
            yield self.env.timeout(random.expovariate(1 / mean_time))


def donut_batch(env, system):
    start_time = env.now

    for stage in ["dough", "shaping", "frying", "glazing", "packaging"]:
        yield env.process(system.station(stage))

    system.completed_batches += 1
    system.donuts_produced += system.batch_size
    system.system_times.append(env.now - start_time)


def production_schedule(env, system, employee_arrival_time, production_orders):
    if employee_arrival_time < 0:
        raise ValueError("Employee arrival time must be 0 or greater")

    if production_orders <= 0:
        raise ValueError("Number of production orders must be greater than 0")

    # Production starts only after the employee arrives
    yield env.timeout(employee_arrival_time)

    for _ in range(production_orders):
        # Check if ingredient storage is still available
        if system.remaining_ingredient_storage <= 0:
            system.lost_orders += 1
        else:
            # One ingredient storage unit is used for one batch
            system.remaining_ingredient_storage -= 1
            system.accepted_orders += 1
            env.process(donut_batch(env, system))

        # Allows SimPy to schedule each production order properly
        yield env.timeout(0)


def run_simulation(
    employee_arrival,
    production_orders,
    ingredient_storage,
    dough,
    shaping,
    frying,
    glazing,
    packaging,
    batch_size,
    donuts_per_box
):
    if employee_arrival >= SIM_TIME:
        raise ValueError("Employee arrival time must be less than 480 minutes")

    results = []

    for r in range(REPLICATIONS):
        random.seed(r)

        env = simpy.Environment()

        system = DonutProductionLine(
            env=env,
            ingredient_storage=ingredient_storage,
            dough=dough,
            shaping=shaping,
            frying=frying,
            glazing=glazing,
            packaging=packaging,
            batch_size=batch_size
        )

        env.process(
            production_schedule(
                env,
                system,
                employee_arrival,
                production_orders
            )
        )

        env.run(until=SIM_TIME)

        boxes_finished = system.donuts_produced // donuts_per_box
        unfinished_orders = system.accepted_orders - system.completed_batches

        results.append({
            "Production Orders": production_orders,
            "Accepted Orders": system.accepted_orders,
            "Completed Batches": system.completed_batches,
            "Unfinished Orders": unfinished_orders,
            "Donuts Produced": system.donuts_produced,
            "Boxes Finished": boxes_finished,
            "Average Station Waiting Time": safe_mean(system.wait_times),
            "Average System Time": safe_mean(system.system_times),
            "Remaining Ingredient Storage": system.remaining_ingredient_storage,
            "Lost Orders": system.lost_orders
        })

    df = pd.DataFrame(results)
    return df.mean().to_dict(), df