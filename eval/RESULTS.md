# Evaluation results

Set: `eval/questions.jsonl`, 40 questions written from the source PDFs (34 answerable with the expected document and page, 6 that the documents cannot answer).

## Retrieval (34 answerable questions)

A hit means a top-k chunk comes from the expected PDF, within one page of the clause.

| Pipeline | Hit@1 | Hit@3 | Hit@5 | MRR | Median latency |
|---|---|---|---|---|---|
| hybrid | 0.471 | 0.676 | 0.765 | 0.579 | 0.1 s |
| hybrid+rerank | 0.647 | 0.735 | 0.824 | 0.7 | 5.3 s |
| hybrid+expansion+rerank | 0.676 | 0.794 | 0.853 | 0.734 | 11.9 s |

## Confidence threshold (all 40 questions)

Below the threshold the assistant says it found no answer instead of guessing.

| Threshold | Answerable answered | Unanswerable refused | Accuracy |
|---|---|---|---|
| 0.0 | 100% | 0% | 85% |
| 0.01 | 100% | 17% | 88% |
| 0.02 | 100% | 17% | 88% |
| 0.05 | 100% | 33% | 90% |
| 0.1 | 100% | 67% | 95% |
| 0.15 | 100% | 67% | 95% |
| 0.2 | 100% | 67% | 95% |
| 0.3 | 97% | 83% | 95% |
| 0.5 | 97% | 83% | 95% |

Current setting: `MIN_RERANK_SCORE=0.1` · best on this set: `0.1`.

## Answers (LLM-as-judge)

Judge: the same local Qwen3 8B, temperature 0, comparing each answer with a hand-written reference. Useful for comparing versions, not an absolute score.

| Metric | Value |
|---|---|
| answered | 34/34 |
| correct (2/2) | 18/34 |
| partly correct (1/2) | 16/34 |
| mean correctness (0-2) | 1.53 |
| faithful to sources | 29/34 |
| answers with a citation | 34/34 |
| correct refusals | 4/6 |
| median latency (s) | 13.2 |

### Not fully correct

- **q03** Asgari ödemeyi bir yılda üç kez ödemezsem kartıma ne olur? → The assistant correctly explains the consequences of not making the minimum payment three times in a year, but the reference answer is more concise and directly addresses the question.
- **q04** Kartım çalındığında bildirimden önceki 24 saatteki harcamalardan ne kadar sorumluyum? → The assistant correctly states the 150 TL limit and mentions the exception for intentional or negligent use, but the reference answer is more concise and directly matches the legal text.
- **q06** Tüketici kredisinden cayma süresi kaç gündür? → The assistant correctly states the 14-day cooling-off period but adds an unsupported detail about the contract example being given after the contract date.
- **q11** Kullanmadığım kredi kartı için yıllık kart ücreti alınır mı? → The assistant correctly states that the annual fee is not charged if the card is inactive for 180 days, but the answer includes some redundant or unclear phrasing.
- **q16** Garanti KMH'dan caymak istersem kullandığım tutarı ne zamana kadar ödemeliyim? → The assistant correctly states the 30-day deadline for repaying the used amount and mentions the 14-day notice period, which is supported by the sources.
- **q17** Garanti kredili mevduat hesabında faiz nasıl işler? → The assistant answer introduces concepts not present in the sources, such as 'vadesiz mevduat hesaplarına uyguladığı faiz oranında hesaplanır' which is not directly supported by the provided text.
- **q18** Akbank'ta borcumu ödemezsem temerrüt faizi nasıl belirlenir? → The assistant incorrectly states that the interest rate is 30% higher than the contract rate, while the correct rate is twice the TCMB Geç Likidite Penceresi rate.
- **q19** İş Bankası'nda temerrüt faizi oranı nasıl hesaplanır? → The assistant's answer is too vague and does not mention the key detail that temerrüt faizi is twice the current interest rate, as stated in the reference answer.
- **q21** Kredi kartı borcu en fazla kaç ay taksitlendirilebilir? → The assistant answer correctly states the maximum number of installments (12 months), but the reference answer specifies 'yetmiş iki ay' (72 months), which is a critical discrepancy.
- **q24** İşlem yapılmayan internet bankacılığı oturumlarına ne yapılmalıdır? → The assistant correctly mentions closing sessions when no action is taken, but adds unnecessary details about two-factor authentication and pre-defined messages not supported by the sources.
- **q25** Kayıp veya çalıntı bildiriminde telefonla görevliye bağlanmak için kimlik doğrulama gerekir mi? → The assistant incorrectly states that identity verification is not required, while the reference answer and sources clarify that verification is not required for risk reports but still requires security measures.
- **q29** İş Bankası tüketici kredisinde erken ödeme nasıl yapılır? → The answer correctly explains early payment and includes the necessary conditions, but adds some details not explicitly stated in the reference answer.
- **q31** Garanti tüketici kredisinde erken ödeme yapabilir miyim? → The assistant answer incorrectly states that there is no refund for public obligations, which is not supported by the sources.
- **q32** İş Bankası'na kartımın çalındığını bildirirsem kart ne olur? → The assistant correctly states that the card will be canceled and a new one issued, but misses the key condition that liability is limited to 150 TL if reported within 24 hours.
- **q33** Akbank kredi kartını kime teslim edebilir? → The assistant correctly identifies the allowed recipients but adds extra information about work address delivery not present in the reference answer.
- **q34** Kredi kartı yıllık aidatı iade edilir mi? → The assistant correctly states that the annual fee is not refundable, but misses the key detail about public obligations not being refundable as in the reference answer.
