from flask import Flask, render_template, request
from simulation import run_simulation
from graph import create_graph
from utils import get_float, get_int

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    graph = None
    error = None

    if request.method == "POST":
        try:
            arrival = get_float(request.form, "arrival")
            dough = get_float(request.form, "dough")
            shaping = get_float(request.form, "shaping")
            frying = get_float(request.form, "frying")
            glazing = get_float(request.form, "glazing")
            packaging = get_float(request.form, "packaging")
            batch_size = get_int(request.form, "batch_size")

            result, df = run_simulation(
                arrival,
                dough,
                shaping,
                frying,
                glazing,
                packaging,
                batch_size
            )

            graph = create_graph(df)

        except Exception as e:
            error = str(e)

    return render_template("index.html", result=result, graph=graph, error=error)

if __name__ == "__main__":
    app.run(debug=True)