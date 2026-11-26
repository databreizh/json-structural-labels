# Retester sous Windows

Décompresse le dossier pour obtenir `C:\json\json-labels-artifact`.
Utilise une invite **cmd.exe** et Python 3.10 ou plus récent.

```bat
cd /d C:\json\json-labels-artifact
python --version
python -m unittest discover -s tests -v
python verify_reference.py
python reproduce.py --profile smoke
```

Si les contrôles passent, lance toutes les mesures du papier :

```bat
python reproduce.py --profile full
```

Laisse la commande aller jusqu’au message `Results:`. Chaque campagne affiche
le nombre de lignes validées. Les essais à 100 000 nœuds peuvent prendre
plusieurs minutes. Les vérifications restent actives pendant les mesures.

La commande imprime un chemin vers un dossier sous `runs`. Copie ce chemin
à la place de DOSSIER dans les deux commandes suivantes :

```bat
python compare_results.py DOSSIER
python bundle_results.py DOSSIER
```

Envoie le ZIP obtenu. Il contient les CSV et le journal de l’exécution.
La comparaison aux références contrôle les compteurs déterministes. Les
latences dépendent de ta machine et seront analysées à partir des nouvelles mesures.

En cas d’erreur, envoie le message affiché et le dossier de résultats incomplet.
Le fichier `report.json` indique l’étape qui a échoué et chaque sous-dossier
contient un `run.log`. Pour reprendre seulement une campagne, par exemple :

```bat
python reproduce.py --profile full --only objects
```

Les données sont incluses. Aucune installation complémentaire n’est nécessaire
pour les mesures, les tests et la validation. Matplotlib est utile uniquement
pour régénérer les figures avec `python figures.py`.
