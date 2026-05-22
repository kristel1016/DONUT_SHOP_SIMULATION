import traceback
from flask import Flask, render_template, request

from simulation import run_simulation
from graph import create_graph
from utils import get_float, get_float_allow_zero, get_int


# Initialize Flask application
app = Flask(__name__)


# Constant simulation time used in the system
SIMULATION_TIME = 480  # 480 minutes = 8 hours


def build_result_summary_explanation(
    result,
    employee_arrival,
    production_orders,
    donuts_per_box
):
    """
    Builds a simple human-readable explanation based on the simulation results.

    Parameters:
        result (dict): The computed average simulation results.
        employee_arrival (float): Time when employee arrives.
        production_orders (int): Number of planned production orders.
        donuts_per_box (int): Number of donuts required per box.

    Returns:
        list: A list of explanation sentences to display on the webpage.
    """

    # Extract the important result values from the simulation output
    accepted_orders = result["Accepted Orders"]
    completed_batches = result["Completed Batches"]
    unfinished_orders = result["Unfinished Orders"]
    lost_orders = result["Lost Orders"]
    donuts_produced = result["Donuts Produced"]
    boxes_finished = result["Boxes Finished"]
    station_waiting = result["Average Station Waiting Time"]
    system_time = result["Average System Time"]

    explanation = []

    #accepted production orders
    explanation.append(
        f"The simulation processed an average of {round(production_orders)} planned production orders. "
        f"Out of these, approximately {round(accepted_orders)} orders were accepted for production."
    )

    #lost orders caused by insufficient ingredient storage
    if lost_orders > 0:
        explanation.append(
            f"There were approximately {round(lost_orders)} lost orders because the ingredient storage "
            f"was not enough to support all planned production orders."
        )
    else:
        explanation.append(
            "There were no lost orders because the ingredient storage was enough for the planned production orders."
        )

    #unfinished orders within the 480-minute simulation period
    if unfinished_orders > 0:
        explanation.append(
            f"Approximately {round(unfinished_orders)} accepted orders were unfinished because they were not "
            f"completed within the {SIMULATION_TIME}-minute production period."
        )
    else:
        explanation.append(
            f"All accepted orders were completed within the {SIMULATION_TIME}-minute production period."
        )

    #completed batches, donuts produced, and boxes finished
    explanation.append(
        f"The system completed approximately {round(completed_batches)} batches, producing around "
        f"{round(donuts_produced)} donuts and {round(boxes_finished)} complete boxes. "
        f"Each box contains {donuts_per_box} donuts."
    )

    #effect of employee arrival time
    if employee_arrival > 0:
        explanation.append(
            f"The employee arrived after {employee_arrival:.2f} minutes, which reduced the available production time."
        )
    else:
        explanation.append(
            f"The employee arrived at the start of the operation, allowing the full {SIMULATION_TIME} minutes "
            f"to be used for production."
        )

    #average station waiting time
    if station_waiting > 10:
        explanation.append(
            f"The average station waiting time is {station_waiting:.2f} minutes. This means some batches waited "
            f"before being processed because the production stations were busy."
        )
    else:
        explanation.append(
            f"The average station waiting time is {station_waiting:.2f} minutes. This means the production flow "
            f"had limited delay."
        )

    #average system time
    explanation.append(
        f"The average system time is {system_time:.2f} minutes. This represents the average time needed for "
        f"one completed batch to pass through the whole production process."
    )

    return explanation


@app.route("/", methods=["GET", "POST"])
def index():
    """
    Main route of the system.

    GET  - Displays the input form.
    POST - Reads user inputs, runs the simulation, creates the graph,
           and displays the result summary.
    """

    # Default values before running the simulation
    result = None
    graph = None
    error = None
    summary_explanation = []

    if request.method == "POST":
        try:
            # Get general simulation inputs from the form
            employee_arrival = get_float_allow_zero(request.form, "employee_arrival")
            production_orders = get_int(request.form, "production_orders")
            ingredient_storage = get_int(request.form, "ingredient_storage")

            # Get processing time inputs for each production stage
            dough = get_float(request.form, "dough")
            shaping = get_float(request.form, "shaping")
            frying = get_float(request.form, "frying")
            glazing = get_float(request.form, "glazing")
            packaging = get_float(request.form, "packaging")

            # Get batch and packaging inputs
            batch_size = get_int(request.form, "batch_size")
            donuts_per_box = get_int(request.form, "donuts_per_box")

            # Run the simulation and get the average results
            result, df = run_simulation(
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
            )

            # Create bar graph from simulation results
            graph = create_graph(df)

            # Create simple explanation for the simulation result
            summary_explanation = build_result_summary_explanation(
                result=result,
                employee_arrival=employee_arrival,
                production_orders=production_orders,
                donuts_per_box=donuts_per_box
            )

        except Exception as e:
            # Print full error in terminal for debugging
            traceback.print_exc()

            # Display readable error message on the webpage
            error = str(e)

    return render_template(
        "index.html",
        result=result,
        graph=graph,
        error=error,
        summary_explanation=summary_explanation
    )

if __name__ == "__main__":
    app.run(debug=True)