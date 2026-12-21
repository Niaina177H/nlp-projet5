# Origine de l'audio

`audio.wav` est lu par des **voix de synthèse** (`scripts/voix_synthese.py`, modèles Piper exécutés hors ligne avec sherpa-onnx), pas par des personnes : Miora = Jessica, Tsiry = Pierre, Lalaina = Siwis, Rado = Tom.

Le texte lu est le dialogue de `scenario.md`, recopié dans `transcription_reference.txt`. Pour le remplacer par un vrai enregistrement, remplacer `audio.wav`, refaire la transcription de référence à l'écoute et supprimer `tours_reference.json` et ce fichier.
