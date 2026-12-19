# LessonForge

Turn a public article into a teacher-reviewed, interactive three-question
lesson. The live path follows the starter's sequence.

- Qwen Cloud writes a short Python program from the article.
- Daytona runs it in a fresh, temporary sandbox and returns the lesson JSON.
- Nosana explains the resulting lesson using an actively served model.
- A teacher reviews the quiz. An Alook agent can bring the review to a room,
  request a decision and publish an approved Page.

## Run the offline demo

Python 3.10+ is sufficient.

```sh
python3 lessonforge.py serve
```

Open http://127.0.0.1:8765 and choose **Try offline sample**. This mode uses
fixed sample content and simulates external services. It does not demonstrate
live sponsor integrations.

## Run with the sponsors

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
cp .env.example .env
```

Fill in the values in `.env`, then load them into your shell.

```sh
set -a
source .env
set +a
python3 lessonforge.py serve
```

Use your regional Alibaba Model Studio OpenAI-compatible base URL and an
available Qwen model. Nosana's inference endpoint lists currently served
models at `GET https://inference.nosana.com/v1/models` with bearer
authentication. Select one for `NOSANA_MODEL`. A paid Daytona sandbox and
model calls may incur charges.

Paste a public text article URL, choose a reading level and generate. The
progress page shows each stage. Article extraction supports static HTML and
plain text, with a 1 MB download limit and a 12,000-character input cap.
JavaScript-only pages may not work.

## Alook review

See [ALOOK_AGENT.md](ALOOK_AGENT.md). Generate from the UI or CLI, then give
the lesson ID to the connected Alook agent. The review output contains the
exact approval command. An approved lesson can also be downloaded from the
teacher screen. Alook publication is a manual agent handoff.

```sh
python3 lessonforge.py build 'https://example.org/article'
python3 lessonforge.py review LESSON_ID
```

## Demo in three minutes

1. Show a selected public article and choose the reading level.
2. Generate the lesson and show the Qwen, Daytona and Nosana stages.
3. Answer the quiz live. Have the teacher approve the lesson in Alook and
   show the exported Page or publish it through the connected agent.

## Operational scope

One build runs at a time. Fetches and model calls retry transient failures
once, execution has a 20-second limit, and the sandbox has a 10-minute
wall-clock TTL. The app requests sandbox deletion in a finally block.
Task events and lesson records persist in `.lessonforge/`. Approval is bound
to the lesson's content digest. This local prototype has no authenticated
multi-user identity, durable job queue, or automatic Alook integration.
Use a production identity system, durable workers, provider spending
limits and an observability collector before deploying publicly. Lesson
answers require teacher review for factual accuracy.

## Tests

```sh
python3 -m unittest -v
```

## References

- [Daytona Python SDK](https://www.daytona.io/docs/python-sdk/)
- [Daytona code execution](https://www.daytona.io/docs/en/python-sdk/sync/process/)
- [Qwen model documentation](https://www.alibabacloud.com/help/en/model-studio/text-generation-model)
- [Nosana inference](https://learn.nosana.com/llm/)
- [Alook](https://alook.ai/)
