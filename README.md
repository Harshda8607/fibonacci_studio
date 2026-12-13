# 🌀 Fibonacci Studio

**Explore Numbers. Generate Sequences. Analyze Performance.**

Fibonacci Studio is a graphical web application (built with **Python + Streamlit**) that generates exact
Fibonacci sequences, validates input safely, visualizes how the numbers grow, and measures real execution
time with Python's `timeit`. It runs in the browser. There is no command-line interface.

| Generator | Visualization |
|---|---|
| ![Generator](screenshots/1_generator.png) | ![Visualization](screenshots/2_visualization.png) |

| Performance Analytics | Mobile |
|---|---|
| ![Analytics](screenshots/3_analytics.png) | ![Mobile](screenshots/5_mobile.png) |

*(All screenshots were taken from the running application.)*

---

## 1. Features

| Section | What it does |
|---|---|
| **Header** | Logo (Fibonacci squares + golden spiral), title, subtitle, welcome text and a 4-button navigation menu |
| **Generator** | Input "Enter Fibonacci Index", **Generate Sequence** and **Reset** buttons, example buttons (5, 10, 20, 30, 50), live validation messages |
| **Results** | Sequence chips (final number highlighted in gold), **Total Elements**, **Final Fibonacci Value**, **Input Index**, full table and CSV download |
| **Visualization** | Animated number chips, step explorer (F(k−2) + F(k−1) = F(k)), growth chart (linear/log), golden-ratio chart, math explanation with a live check |
| **Analytics** | Choose input sizes, press **Run Performance Test**, see a results table, line chart and bar chart of **real** `timeit` measurements |
| **History** | Previous generations with their results, **Regenerate** for any entry, **Clear History** |

Nothing in the Analytics page is pre-filled: before you press the button it shows "No measurements yet".

---

## 2. Project Structure

```
fibonacci_studio/
├── app.py               # Streamlit GUI (pages, styling, buttons)
├── fibonacci.py         # Fibonacci algorithm + input validation (no GUI code)
├── benchmark.py         # timeit benchmarking
├── test_fibonacci.py    # 37 unit + end-to-end tests
├── requirements.txt     # streamlit, plotly, pandas
├── README.md            # this guide
├── .streamlit/config.toml   # theme and server settings
└── screenshots/         # real screenshots of the app
```

| File | Key functions |
|---|---|
| `fibonacci.py` | `parse_index(text)` turns typed text into a valid integer or raises `ValueError` with a friendly message. `generate_fibonacci(n)` returns `[F(0) … F(n)]`. `build_result(n)` returns a dictionary and never raises. `consecutive_ratios(seq)` returns F(k)/F(k−1). |
| `benchmark.py` | `time_generation(n)` times one input with `timeit`. `run_benchmark(sizes)` times many inputs. `format_time(s)` prints ns / µs / ms / s. |
| `app.py` | One function per page (`page_generator`, `page_visualization`, `page_analytics`, `page_history`) plus callbacks that connect every button to the Python code. |

---

## 3. How to Run

**Requirement:** Python 3.9 or newer (`python --version`).

### Terminal (any system)
```bash
cd fibonacci_studio

# optional but recommended: a virtual environment
python -m venv .venv
.venv\Scripts\activate            # Windows
source .venv/bin/activate         # macOS / Linux

pip install -r requirements.txt
streamlit run app.py
```
Your browser opens at **http://localhost:8501**. Press `Ctrl + C` in the terminal to stop the app.

### VS Code
1. Install the **Python** extension. `File → Open Folder…` and choose `fibonacci_studio`.
2. Open the terminal (`Ctrl + ` `) and run the commands above (`pip install -r requirements.txt`, then `streamlit run app.py`).
3. Select the interpreter with `Ctrl + Shift + P → Python: Select Interpreter` if VS Code asks.

### PyCharm
1. `File → Open…` and choose the folder. Set up a virtual-environment interpreter when asked.
2. Open the **Terminal** tab and run `pip install -r requirements.txt`, then `streamlit run app.py`.
   (Alternatively: `Run → Edit Configurations → + Python`, choose *Module name* `streamlit`, *Parameters* `run app.py`.)

> Do **not** start the app with `python app.py`. Streamlit apps must be started with `streamlit run app.py`.

---

## 4. Using the App

1. **Generator**: type an index (for example `10`) and press **Enter** or **Generate Sequence**. Tap an example (5, 10, 20, 30, 50) to generate instantly. **Reset** clears everything.
2. **Visualization**: move *Highest index n* and *Explore step k*. The three highlighted chips show how F(k) is the sum of the two numbers before it. **Replay** restarts the animation.
3. **Analytics**: choose the input sizes, press **🚀 Run Performance Test**, then switch between the line and bar chart. Turn on *Logarithmic axes* to compare very different sizes.
4. **History**: every successful generation is saved. **🔁 Regenerate** reopens it in the Generator. **Clear History** removes all entries.

### Input limit vs. number of elements
The input `n` is the **index of the last number**. The result is `F(0) … F(n)`, so you always receive **n + 1** elements.

| Input n | Result | Elements |
|---:|---|---:|
| 0 | `[0]` | 1 |
| 1 | `[0, 1]` | 2 |
| 5 | `[0, 1, 1, 2, 3, 5]` | 6 |
| 10 | `[0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55]` | 11 |

---

## 5. Input Validation

All checks are in `parse_index()` (typed text) and `validate_index()` (values passed to code).

| User types | Message shown |
|---|---|
| *(nothing)* | Please enter a Fibonacci index. |
| `-5` | Negative values are not allowed. |
| `abc`, `12abc`, `1e3`, `1,000` | Please enter a valid integer. |
| `3.5`, `.5`, `5.` | Decimal values are not allowed. Please enter a whole number. |
| `10001` or more | Index is too large. Please enter a value up to 10,000. |
| `0` | Generates `[0]` |
| `  12  `, `+7`, `007` | Accepted (12, 7, 7) |

The 10,000 limit is a safety cap so the page stays fast. F(10000) has 2,090 digits and is still exact.
Every error is caught and shown inside the card, so the app does not crash.
Calling `generate_fibonacci()` directly with a wrong type (string, float, `None`, `True`) raises `TypeError`, and a
negative or too-large number raises `ValueError`.

---

## 6. The Algorithm

```python
sequence = [0]                      # F(0)
if n == 0:
    return sequence
sequence.append(1)                  # F(1)
for _ in range(2, n + 1):           # F(2) ... F(n)
    sequence.append(sequence[-1] + sequence[-2])
return sequence
```

* **Exact:** it uses only integer additions, and Python integers have unlimited size. For example
  `F(100) = 354224848179261915075` exactly. A decimal formula (Binet) would be wrong from about n = 70.
* **Fast:** each term is calculated once. Plain recursion repeats work and takes exponential time.

| | Complexity |
|---|---|
| Time | **O(n)** additions. Counting the growing digit length of the numbers, the exact cost is about O(n²) bit operations. |
| Space | **O(n)** numbers stored in the list. |

---

## 7. Performance Benchmarking with `timeit`

```python
timer = timeit.Timer(lambda: generate_fibonacci(n))
best_total = min(timer.repeat(repeat=5, number=200))
seconds_per_call = best_total / 200
```

* The lambda calls the **real** `generate_fibonacci`, so the actual function is measured.
* `number` calls per run reduce timer noise. `repeat` runs are made and the **fastest** is kept
  (the run least disturbed by other programs). You can change both in the Analytics page.
* Results are kept in `st.session_state` and drawn with Plotly. No value is estimated or hard-coded.

Example from one real run (your computer will give different numbers):

| Input n | Elements | Time per call |
|---:|---:|---:|
| 10 | 11 | 0.64 µs |
| 100 | 101 | 5.79 µs |
| 1,000 | 1,001 | 124.7 µs |
| 5,000 | 5,001 | 1.04 ms |

The time grows faster than the input because the numbers themselves get longer, so each addition takes more work.
The app calculates this explanation from your own measurements.

---

## 8. Testing

```bash
python -m unittest -v
```

**37 tests**, all passing:

* `generate_fibonacci`: 0, 1, 5, 10, the n + 1 rule, the recurrence for 200 terms, exact F(100) and F(200), n = 10,000.
* `parse_index`: valid inputs, empty, negative, letters, decimals, too large, and the exact required messages.
* `build_result`, `consecutive_ratios` (converges to the golden ratio) and the benchmark functions.
* **End-to-end tests with Streamlit's `AppTest`**: the real app is started headlessly and its buttons are pressed
  (Generate, Reset, examples, validation messages, History → Regenerate / Clear, Visualization, Analytics).

| Test | Input | Expected | Result |
|---|---:|---|:---:|
| Zero | 0 | `[0]` | ✅ |
| One | 1 | `[0, 1]` | ✅ |
| Normal | 5 | `[0, 1, 1, 2, 3, 5]` | ✅ |
| Larger | 10 | `[0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55]` | ✅ |
| Negative | -5 | Negative values are not allowed. | ✅ |
| Letters | abc | Please enter a valid integer. | ✅ |
| Decimal | 3.5 | Decimal values are not allowed. | ✅ |
| Empty | *(blank)* | Please enter a Fibonacci index. | ✅ |

---

## 9. Responsive Design

* **Desktop:** four-column navigation, wide cards, side-by-side result cards.
* **Tablet / phone:** navigation becomes a 2 × 2 grid, cards stack vertically, the example buttons stay on one row,
  chips and fonts shrink, and the decorative spiral is hidden on small screens.
* Animations stop for visitors who have "reduce motion" enabled in their system settings.

---

## 10. Deploy Online (optional)

1. Upload the project to a GitHub repository.
2. Go to **share.streamlit.io**, sign in with GitHub, choose the repository and set the main file to `app.py`.
3. Streamlit Community Cloud installs `requirements.txt` and gives you a public link.

---

## 11. Notes and Troubleshooting

* **History is per browser session.** It is kept while the page stays open and resets when you reload the page.
* **Fonts** (Sora, DM Sans, DM Mono) load from Google Fonts. Without internet the app uses system fonts and works the same.
* `streamlit: command not found` → run `python -m streamlit run app.py`.
* Port already in use → `streamlit run app.py --server.port 8502`.
* Benchmark numbers differ between computers and between runs. That is normal.

*Built with Python, Streamlit and Plotly.*
