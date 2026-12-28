# Campus Q&A · Reducate.ai Part A

A command-line extractive assistant for [On the Opportunities and Risks of Foundation Models](https://arxiv.org/pdf/2108.07258), 214 PDF pages in the tested copy.

## First run
Install Python 3.11 or 3.12 and [Ollama](https://ollama.com/download). Open Ollama. In a terminal inside this extracted folder run

    python -m pip install -r requirements.txt
    ollama pull qwen2.5:1.5b
    python assistant.py

On Windows you can use py instead of python. On Linux start ollama serve in another terminal if the service is stopped. Initial setup depends on download speed. If the PDF download fails, save the linked report beside assistant.py as foundation.pdf. After setup disconnect Wi-Fi and run python assistant.py again.

Try “What is a foundation model?” without quotation marks. Compare the passage against the displayed PDF page in your viewer. Try “What is my personal university registration number?” and check for abstention. Press Enter on a blank line to exit.

## Explain the design
PyMuPDF extracts each page separately. The app splits the text into sentences, ranks matches by inverse document frequency with a length penalty and a definition heuristic, and sends seven candidates to Qwen2.5 1.5B via local Ollama. The model selects a passage ID or zero. Python returns the selected text and its original PDF page, so the model cannot invent page numbers. Whitespace and hyphenation are normalized. PDF viewer numbering may differ from printed numbers.

A wrong selection is still possible. Keyword search may miss synonyms, sentence splitting may break tables, and a single quote may not answer multi-part questions. No cloud model or paid API is used.

## Checks
After first run, run python test_local.py to test retrieval and rejection of invalid or absent selections with a simulated selector. This does not test Ollama. Verify real answers on your laptop before submitting. Upload the source, README, requirements and test to GitHub. The report downloads automatically.

AI assistance disclosure to adapt after testing — ChatGPT helped design and write the Python code, documentation and retrieval checks. Qwen2.5 selects answer passages locally. Record your own time and changes separately.

## Windows and evaluation
Install Python with Add to PATH and start Ollama. Double-click Run_Windows.bat. Ask a question, then press Enter on an empty input line and choose Y. Alternatively run python evaluate.py after setup. Back up any earlier results first. The template is a preview. Edit questions.txt before running if changing questions. Keep 10 easy, 10 hard and 5 absent in order, with PDF page, question and expected meaning separated by vertical bars.

The same warmed model and questions run with 3 then 7 passages. Seconds cover retrieval and selection, excluding initial indexing. Peak MiB sums sampled working sets for Python and processes named Ollama every 250 ms. Close unrelated Ollama sessions. Shared memory may be counted twice and GPU memory is excluded. Short spikes may be missed.

Open Evaluation_results.xlsx and grade both tabs. Correct = 1 for a supported answer matching the expected meaning or a correct abstention. Unsupported = 1 for a claimed answer without evidence for the question, including an answer to an absent question. An incorrect abstention scores 0 on both. Check equivalent passages on other pages. Review all 50 outputs and enter the three worst observed errors on Failures with fixes. Use fewer if fewer occurred. Save the reviewed workbook. No accuracy or memory claims are made before running.
