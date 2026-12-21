# Transcription et locuteurs : réunions fictives lues par des voix de synthèse

Généré le 2026-12-19 par `compte-rendu evaluer --corpus fictif-audio`. WER : minuscules, ponctuation retirée, accents gardés (`evaluation/wer.py`). Locuteurs : part du temps de parole d'une seule personne attribuée au bon locuteur, après la meilleure association étiquette ↔ piste (`evaluation/diarisation.py`).

| Réunion | Audio | Whisper | Transcription | Temps / durée | WER | Mots (réf.) | Locuteurs réf. / trouvés | Temps bien attribué | Diarisation |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| reunion_01 | 3.4 min | small | 201 s | 1.0 | 10.1 % | 565 | 3 / 3 | 97 % | 59 s |
| reunion_02 | 3.6 min | small | 238 s | 1.1 | 14.4 % | 616 | 4 / 4 | 93 % | 63 s |
| reunion_03 | 3.8 min | small | 194 s | 0.8 | 15.0 % | 602 | 3 / 3 | 86 % | 93 s |
| reunion_04 | 4.1 min | small | 252 s | 1.0 | 13.1 % | 687 | 3 / 3 | 90 % | 91 s |
| reunion_05 | 3.1 min | small | 212 s | 1.1 | 10.6 % | 498 | 2 / 2 | 100 % | 59 s |