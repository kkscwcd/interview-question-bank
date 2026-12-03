# Java Interview Question Bank

A static website of Java interview questions and answers, organised by category and topic:

| Category | Topics |
|---|---|
| **Core Java** | Java Basics, OOP Concepts, Strings & Immutability, Collections, Lambdas/Streams & Modern Java, Multithreading, Exception Handling, Serialization, Inner Classes, JVM/Class Loading & Memory, Java I/O, JDBC, AWT/Swing & Applets |
| **Spring** | Spring Basics & Modules, IoC Container & Beans, AOP, Data Access & JDBC Template |
| **Spring Boot** | What's New in Spring Boot 3 & 4, Auto-configuration & Starters, Configuration & Profiles, Bean Loading & Lifecycle, REST APIs & Validation, Exception Handling, Security, Spring Data Repositories, Transactions & Isolation Levels, AOP, RestTemplate/WebClient/RestClient, GraphQL & gRPC, Actuator & Production, Spring Batch, Testing |
| **Event-Driven & Messaging** | Fundamentals, Apache Kafka, RabbitMQ, ActiveMQ, AWS SQS, Solace PubSub+, Consuming in Spring Boot (comparison), Idempotency/Retries & Reliability, Runtime Challenges & Troubleshooting |
| **Hibernate & JPA** | Hibernate Basics, Configuration & Mapping, Session/Transactions & Object States, HQL & Criteria, Caching & Performance |
| **SQL** | SQL Basics & Theory, Practical SQL Queries (Nth highest salary, joins, duplicates, window functions), Querying/Joins & Data Modeling, Transactions/Indexing & Performance |
| **Git** | Git Basics, Branching & Merging, Undoing Changes & History, Remotes & Collaboration, Workflows & Best Practices |
| **Senior Backend & System Design** | Ownership & Behavioural, Billing Correctness & Data Consistency, CI/CD/Kubernetes & Observability, Whiteboard Scenarios |

The site has full-text search (press `/`), a filter on each topic page, show/hide answers for self-testing, a random-question button, links to individual questions, dark mode and a phone layout. There is no framework and nothing to install for visitors: it's plain HTML, CSS and JS.

## Run it locally

The site is already built in `docs/`. From the repository folder, start a local web server (Python 3 is preinstalled on macOS):

```bash
python3 -m http.server 8000 --directory docs
```

Then open <http://localhost:8000> in your browser. Press `Ctrl+C` in the terminal to stop the server.

To use a different port, change `8000` (e.g. `python3 -m http.server 9000 --directory docs`). If you have Node.js instead, `npx serve docs` works too.

After editing anything in `content/`, rebuild before refreshing the page (needs [pandoc](https://pandoc.org/installing.html), `brew install pandoc`):

```bash
python3 build.py
```

## Folder layout

```
content/                 ← the questions (edit these)
  core-java/
    _index.md            ← category title, order, description
    collections.md       ← one file per topic
    ...
  spring/  spring-boot/  event-driven/  hibernate/
site/                    ← stylesheet and browser script
build.py                 ← turns content/ into the website
docs/                    ← the generated website (what gets hosted)
tools/import_word.py     ← one-off importer for the original Word documents
tools/merge-log.txt      ← which duplicate questions were merged on import
```

## Adding or editing questions

Each topic file is Markdown. Every `##` heading is a question, and everything under it is the answer:

````markdown
---
title: Auto-configuration
order: 1
---

## What does @SpringBootApplication do?

It combines `@Configuration`, `@EnableAutoConfiguration` and `@ComponentScan`.

```java
@SpringBootApplication
public class App {
    public static void main(String[] args) { SpringApplication.run(App.class, args); }
}
```
````

- **New topic:** add a new `.md` file in the category folder (e.g. `content/spring-boot/auto-configuration.md`). `order` sets its position in the menu.
- **New category:** add a folder with an `_index.md` containing `title`, `order` and `description`.

Then rebuild:

```bash
python3 build.py
```

`build.py` needs Python 3.8+ and [pandoc](https://pandoc.org/installing.html) (`brew install pandoc`). Open `docs/index.html` in a browser to check the result, or run a local server:

```bash
python3 -m http.server 8000 --directory docs
```

## Hosting for free

The `docs/` folder is the complete site, so any static host works.

| Host | Cost | Private repo? | Notes |
|---|---|---|---|
| **GitHub Pages** | Free | Public repos only on the free plan (private needs GitHub Pro) | Simplest if the repo is public |
| **Cloudflare Pages** | Free | Yes | Unlimited bandwidth; good choice to keep the repo private |
| **Netlify** | Free tier | Yes | Drag-and-drop the `docs/` folder or connect the repo |
| **Vercel** | Free tier (personal use) | Yes | Connect the repo; output directory `docs` |

### GitHub Pages

1. Create a repository on GitHub (e.g. `java-interview-questions`) and push this folder:
   ```bash
   git remote add origin https://github.com/<your-username>/java-interview-questions.git
   git push -u origin main
   ```
2. On GitHub, go to **Settings → Pages** and set **Source** to *Deploy from a branch*, **Branch** to `main` and **Folder** to `/docs`.
3. After a minute the site is live at `https://<your-username>.github.io/java-interview-questions/`.

### Cloudflare Pages (works with a private repo)

1. Push the repo to GitHub (private is fine).
2. In the Cloudflare dashboard, open **Workers & Pages → Create → Pages → Connect to Git** and pick the repo.
3. Leave the build command empty and set the **output directory** to `docs`.

### Using your own domain

All of these hosts support custom domains. Add the domain in the host's settings, then create the DNS record it asks for (usually a `CNAME`) at your domain registrar.

## Re-importing from the Word documents

The original Core Java, Spring and Hibernate questions were imported from the `.doc`/`.docx` files in the `Collections` folder plus `My solution/javagiant/MyCoreJavaQuestion.doc`:

```bash
python3 tools/import_word.py "/path/to/Interview question"
```

The importer splits each document into questions, puts code samples in code blocks, merges duplicate questions (see `tools/merge-log.txt`) and files each question under a topic. To import another document, add it to `SOURCES` in the script.

**Re-running it overwrites the imported topic files** in `content/core-java`, `content/spring` and `content/hibernate`, including the senior playbook questions merged into them later, so only do that before you edit those by hand.

The three "Senior ... Interview" playbooks (`Interview Prepration` folder) were added with a one-off two-step import: `tools/import_playbooks.py` converts them to JSON, and `tools/merge_playbooks.py` appends the questions to their topics and merges duplicates under **In more depth**. Don't run the merge step again: it would append everything a second time.
