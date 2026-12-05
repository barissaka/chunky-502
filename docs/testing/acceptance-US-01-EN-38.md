# US-01 acceptance test (EN-38, CHUNKY-231)

The four test cases of US-01 "Ask in my own words" from the [story requirements page](../backlog/03-story-requirements-for-epic-01-asking-questions-and-getting-sourced-answers.md), run one by one in the web interface. Each result has a screenshot; each failed test case has its own Jira item linked to US-01.

| | |
|---|---|
| Date | 2026-12-05 |
| Tester | Ekin Deniz Öztürk |
| Build | `main` at `4a433fa` (the beta, D9), `streamlit run src/ui/app.py` on the laptop, settings of `config/rag.yaml` (`answer_v5`, gpt-oss-120b on Vertex AI) |
| How | One new chat ("Yeni Sohbet") per test case; screenshots in [`screenshots/EN-38/`](screenshots/EN-38/) |

## Results

| ID | Criterion checked | Steps | Expected result | Actual result | Result | Screenshot |
|---|---|---|---|---|---|---|
| TC-01-1 | Turkish question gets a Turkish answer | Typed "Hız limitini aşarsam ne kadar ceza öderim?" and sent. | The answer is written in Turkish. | The reply is in Turkish: a clarifying question ("Netleştirmem gereken bir nokta var: …") on the place (inside or outside a settlement) and the size of the excess, with option buttons (request `local-20261205-174421`). | **Pass** | [TC-01-1.png](screenshots/EN-38/TC-01-1.png) |
| TC-01-2 | Everyday wording is understood | Typed "kırmızı ışıkta geçtim" and sent; repeated in a new chat. | The answer gives the sanctions that the document set lays down for running a red light. | Both times the fixed out-of-scope reply: "Bu konu, asistanın kullandığı altı mevzuat metninde yer almıyor." (request `local-20261205-174633`). No sanction is given, although KTK Art. 47 covers it. | **Fail** (2 of 2 tries) | [TC-01-2.png](screenshots/EN-38/TC-01-2.png) |
| TC-01-3 | Answer or error, never a blank screen | (a) Sent "Araçların ilk muayenesi ne zaman yapılır?". (b) Switched Wi-Fi off and sent "Elektrikli skuter hangi yollarda kullanılamaz?"; switched Wi-Fi on again. | With the service on, an answer appears. With the service off, an error message appears. The screen is never frozen or blank. | (a) Answer in 5.9 s: first inspection periods by vehicle type, in a table. (b) Red error message "Cevap modeli şu anda kullanılamıyor. Lütfen biraz sonra tekrar deneyin."; the page stayed usable. | **Pass** | [TC-01-3a.png](screenshots/EN-38/TC-01-3a.png), [TC-01-3b.png](screenshots/EN-38/TC-01-3b.png) |
| TC-01-4 | Empty message is not sent | (a) Left the question box empty and pressed send. (b) Typed only spaces and sent. | Nothing is sent and the interface asks the user to type a question. | (a) The send button is inactive; nothing is sent. (b) Nothing is sent; a yellow notice "Lütfen bir soru yazın." appears. | **Pass** | [TC-01-4a.png](screenshots/EN-38/TC-01-4a.png), [TC-01-4b.png](screenshots/EN-38/TC-01-4b.png) |

**3 of 4 test cases pass; TC-01-2 fails.**

## Observation on TC-01-2

The same topic in formal wording, the suggestion button "Kırmızı ışıkta geçmenin cezası ne kadar?", is answered correctly: 5,000 TL for a first violation and 10,000 / 15,000 / 20,000 / 30,000 / 80,000 TL for the second to sixth, citing KTK Art. 47 (checked against the text of the Law) ([TC-01-2-observation.png](screenshots/EN-38/TC-01-2-observation.png)). The retrieval and the answer therefore work for the topic; the short sentence in the user's own words, with no question in it, is taken as out of scope. This matches the declined own-case questions seen in E9 ("Ehliyetime el konur mu?") and in the US-08 review.

Notes on the passing cases: in TC-01-1 the first reply is a clarifying question, which is allowed by the clarify-or-answer rule (two conditions missing); the language is what this case checks. In TC-01-4 an empty box cannot be sent at all, so no notice is shown; the notice appears when the message holds only spaces.

## Jira

| Test case | Jira item | Status |
|---|---|---|
| TC-01-2 | [CHUNKY-234](https://chunky-502.atlassian.net/browse/CHUNKY-234) US-01 TC-01-2: "kırmızı ışıkta geçtim" is declined as out of scope — linked to US-01 ([CHUNKY-124](https://chunky-502.atlassian.net/browse/CHUNKY-124)) and EN-38 (CHUNKY-231) | opened 05/12/2026 |

Text of the item: In the beta (`main` at `4a433fa`), the everyday-words question "kırmızı ışıkta geçtim" gets the fixed out-of-scope reply instead of the sanctions for running a red light (KTK Art. 47: 5,000 TL fine; 60-day licence withdrawal if it causes an accident), in 2 of 2 tries (request `local-20261205-174633`, 05/12/2026; screenshot `docs/testing/screenshots/EN-38/TC-01-2.png`). The formal question "Kırmızı ışıkta geçmenin cezası ne kadar?" is answered correctly. Fails US-01 AC2. Acceptance: the question returns the KTK Art. 47 sanctions in 3 of 3 tries, and the US-06 decline checks still pass.
