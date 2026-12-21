# Transcription et locuteurs : vraies réunions

Généré le 2026-12-19 par `compte-rendu evaluer --corpus reelles`. WER : minuscules, ponctuation retirée, accents gardés (`evaluation/wer.py`). Locuteurs : part du temps de parole d'une seule personne attribuée au bon locuteur, après la meilleure association étiquette ↔ piste (`evaluation/diarisation.py`).

| Réunion | Audio | Whisper | Transcription | Temps / durée | WER | Mots (réf.) | Locuteurs réf. / trouvés | Temps bien attribué | Diarisation |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| reelle_02 | 6.8 min | small | 552 s | 1.3 | 35.0 % | 1420 | 4 / 4 | 92 % | 131 s |
| reelle_03 | 6.3 min | small | 425 s | 1.1 | 41.5 % | 1771 | 4 / 4 | 87 % | 103 s |
| reelle_04 | 7.0 min | small | 586 s | 1.4 | 34.5 % | 1298 | 3 / 3 | 82 % | 99 s |
| reelle_05 | 6.8 min | small | 250 s | 0.6 | 25.5 % | 980 | 3 / 3 | 93 % | 91 s |
| reelle_06 | 7.8 min | small | 342 s | 0.7 | 36.7 % | 1288 | 2 / 2 | 99 % | 100 s |