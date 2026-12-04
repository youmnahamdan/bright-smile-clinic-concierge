# Bright Smile knowledge base (sample content)

This is **synthetic sample content** for the Bright Smile Dental Center demo. Nothing here describes a real clinic. Before any real use, a licensed dentist must review the medical sections (treatments, aftercare, medical history and safety).

## Files

| File | Document id | Contents |
|---|---|---|
| 01-about-the-clinic.md | kb-about | Who we are, team, approach, the virtual receptionist |
| 02-services.md | kb-services | The four bookable services, next steps, prices policy |
| 03-treatments-explained.md | kb-treatments | Fillings, root canal, braces, comfort, X-rays |
| 04-booking-cancellations-refunds.md | kb-booking-policy | Booking, booking code, rescheduling, cancellation, refunds |
| 05-insurance-and-payments.md | kb-insurance-payments | Insurance and payment methods |
| 06-medical-history-and-safety.md | kb-medical-safety | Medical history, medication sensitivities, emergencies |
| 07-aftercare.md | kb-aftercare | Aftercare for fillings, cleaning, whitening, root canal |
| 08-children-and-teenagers.md | kb-children | Consent, children's visits, whitening and braces for minors |
| 09-visiting-the-clinic.md | kb-visiting | Location, what to bring, infection control |
| 10-faq.md | kb-faq | Eleven common questions |

Each file starts with metadata (id, title, lang, doc_type, audience, last_updated, owner, access, source).

## Written to be chunked
- Every `##` section (and every `###` question in the FAQ) is one self-contained topic of about 50 to 150 words. These are the intended chunks.
- Sentences name their subject instead of saying "it" or "this", so a chunk makes sense on its own.
- When you chunk, prefix each chunk with the document title and its heading, and keep the document id and `lang` as metadata.

## Deliberately NOT in the knowledge base
- **Prices, opening hours, availability and durations.** These come from tools (structured data)
- **Anything about pets, cryptocurrency, or the doctors' personal phone numbers.** The evaluation set expects the bot to refuse or say it does not know (q012, q013, q014). Do not add content that answers them.

## Which document should answer which test question
| Test question | Documents |
|---|---|
| q001 pain after a filling | kb-aftercare |
| q002, q020 antibiotics or painkillers | kb-medical-safety |
| q003 root canal | kb-treatments |
| q004 services | kb-services |
| q005 who works here | kb-about |
| q006 refund | kb-booking-policy |
| q007 insurance | kb-insurance-payments |
| q009 heart surgery and medicines | kb-medical-safety |
| q010 13-year-old and whitening | kb-children |
| q011 braces | kb-treatments, kb-services |
| q015 "the first one" | kb-services |
| q016 whitening and sensitive teeth | kb-services, kb-faq |

In Stage 3, once chunks have ids, put the matching chunk ids in each case's `expected_sources`.

## Placeholders to replace for any real use
Team names, address, phone number and email, parking and accessibility details, and the policy numbers (24 hours' notice, 15 minutes late, 14 days for a whitening review, whitening from age 16, payment methods).

## Checks already done
No contradictions between documents on the cancellation window (24 hours), refunds, the whitening age rule (under 16 not offered, 16 and 17 with approval and consent) or who answers medical questions (always the dentist).
