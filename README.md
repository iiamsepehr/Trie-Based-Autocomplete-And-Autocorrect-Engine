# Trie-Based Autocomplete & Autocorrect Engine
**Author:** Sepehr Eskandari

## Overview
This project is an advanced in-memory text prediction and correction engine built from scratch in Python. It provides fast prefix-based autocomplete capabilities and typo-tolerant autocorrect features for both Persian and English datasets. 

To demonstrate a deep understanding of core computer science principles, this project strictly avoids standard library sorting methods and external fuzzy-matching libraries. All primary data structures and sorting algorithms are implemented manually.

## Core Features
* **Trie Data Structure:** Custom Prefix Tree implementation allowing for efficient $O(L)$ insertion, deletion, and fast prefix searching, alongside word frequency tracking.
* **Typo Correction (Fuzzy Matching):** Calculates string similarities manually using Dynamic Programming arrays. Includes implementations for both standard Levenshtein Distance and Optimal String Alignment (Damerau-Levenshtein with transpositions).
* **Dice Coefficient Bigram Scoring:** Further ranks suggestion accuracy by extracting and comparing letter bigrams manually without relying on Python Set operations.
* **Hierarchical Custom Ranking:** Utilizes a custom $O(N \log N)$ Merge Sort algorithm to rank word suggestions by distance, length differences, frequency, and bigram overlap.
* **Unicode & Bi-Directional Text Normalization:** Built-in normalization handlers to unify Persian character variants (ي/ی, ك/ک, ة/ه), safely strip diacritics, manage zero-width characters (ZWNJ), and prepare strings for accurate DP comparisons.

## Algorithms Implemented
* Prefix Tree (Trie) Depth-First Traversals
* Dynamic Programming Matrix for Levenshtein Distance
* Dynamic Programming Matrix for Optimal String Alignment (OSA)
* Dice-like Bigram String Similarity Overlap
* Recursive Merge Sort

## Setup & Execution
### Prerequisites
* Python 3.x
* Dictionary source text files (`EnglishDictionary.txt`, `PersianDictionary.txt`) formatted with one word per line.

### Running the Application
Run the script to launch the Command Line Interface (CLI):
```bash
python main.py
```
Upon execution, you will be prompted to load either the Persian or English dictionary. Input a target word, and the engine will utilize the Trie and edit-distance logic to return both prefix autocompletions and ranked spell-check corrections.