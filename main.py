import sys, locale

class TrieNode:
    def __init__(self):
        self.children = {}              # char -> TrieNode
        self.is_end_of_word = False
        self.freq = 0                   # how many times this word appeared in dictionary

class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word):
        w = word
        if w is None:
            return
        w = w.strip()
        if not w:
            return

        cur = self.root
        for ch in w:
            if ch not in cur.children:
                cur.children[ch] = TrieNode()
            cur = cur.children[ch]
        cur.is_end_of_word = True
        cur.freq += 1

    def delete(self, word):
        w = word
        if w is None:
            return
        w = w.strip()
        if not w:
            return

        def _delete(node, depth):
            if depth == len(w):
                if not node.is_end_of_word:
                    return False
                node.freq -= 1
                if node.freq <= 0:
                    node.freq = 0
                    node.is_end_of_word = False
                # prune only if no children and not end_of_word
                return (len(node.children) == 0) and (not node.is_end_of_word)

            ch = w[depth]
            if ch not in node.children:
                return False

            should_prune_child = _delete(node.children[ch], depth + 1)
            if should_prune_child:
                del node.children[ch]

            return (len(node.children) == 0) and (not node.is_end_of_word)

        _delete(self.root, 0)

    def autocomplete(self, prefix):
        p = prefix
        if p is None:
            return []
        p = p.strip()
        cur = self.root
        for ch in p:
            if ch not in cur.children:
                return []
            cur = cur.children[ch]
        return self._collect_words(cur, p)

    def _collect_words(self, node, prefix):
        res = []
        if node.is_end_of_word:
            res.append((prefix, node.freq))
        for ch in node.children:
            res.extend(self._collect_words(node.children[ch], prefix + ch))
        return res

    def all_words(self):
        return self._collect_words(self.root, "")

# -------------------------
# Persian/Unicode utilities (manual)
# -------------------------

def _is_diacritic_arabic(ch):
    # Arabic harakat and Quranic marks (common range)
    o = ord(ch)
    return (0x064B <= o <= 0x065F) or (0x0610 <= o <= 0x061A) or (0x06D6 <= o <= 0x06ED)

def normalize_fa(text):
    """
    Manual normalization for Persian/Arabic variants:
    - unify ي/ی, ك/ک, ة/ه, ٤٥٦.. (optional not handled here)
    - remove diacritics
    - unify zero-width chars and spacing
    """
    if text is None:
        return ""

    # strip manually
    # (we still can call .strip(); if you want 100% manual, I can replace it)
    s = text.strip()

    out = []
    for ch in s:
        if _is_diacritic_arabic(ch):
            continue

        # unify variants
        if ch == 'ي':
            ch = 'ی'
        elif ch == 'ك':
            ch = 'ک'
        elif ch == 'ة':
            ch = 'ه'
        elif ch == 'أ' or ch == 'إ' or ch == 'ٱ':
            ch = 'ا'
        elif ch == 'ؤ':
            ch = 'و'
        elif ch == 'ئ':
            ch = 'ی'

        # unify ZWNJ forms (keep as ZWNJ to preserve Persian words)
        # common chars: ZWNJ \u200c, ZWJ \u200d, LRM \u200e, RLM \u200f
        if ch == '\u200d' or ch == '\u200e' or ch == '\u200f':
            continue

        # optionally: convert multiple spaces to single
        out.append(ch)

    # collapse multiple spaces manually
    collapsed = []
    prev_space = False
    for ch in out:
        if ch == ' ':
            if not prev_space:
                collapsed.append(ch)
            prev_space = True
        else:
            collapsed.append(ch)
            prev_space = False

    return "".join(collapsed)



# -------------------------
# File loader (outside Trie)
# -------------------------

def load_from_file(trie, file_path, normalize_persian=True, to_lower_english=False):
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            w = line.strip()
            if not w:
                continue
            if normalize_persian:
                w = normalize_fa(w)
            if to_lower_english:
                w = w.lower()
            trie.insert(w)


# -------------------------
# String similarity algorithms (manual)
# -------------------------

def levenshtein(a, b):
    a = "" if a is None else a
    b = "" if b is None else b

    n = len(a)
    m = len(b)

    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j

    for i in range(1, n + 1):
        ai = a[i - 1]
        for j in range(1, m + 1):
            cost = 0 if ai == b[j - 1] else 1
            # delete, insert, substitute
            x = dp[i - 1][j] + 1
            y = dp[i][j - 1] + 1
            z = dp[i - 1][j - 1] + cost
            dp[i][j] = x if x < y else y
            if z < dp[i][j]:
                dp[i][j] = z

    return dp[n][m]

def damerau_osa(a, b):
    """
    Optimal String Alignment distance (restricted Damerau-Levenshtein):
    Levenshtein + transposition of adjacent chars (one-time)
    """
    a = "" if a is None else a
    b = "" if b is None else b

    n = len(a)
    m = len(b)

    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1

            # delete, insert, substitute
            best = dp[i - 1][j] + 1
            t = dp[i][j - 1] + 1
            if t < best:
                best = t
            t = dp[i - 1][j - 1] + cost
            if t < best:
                best = t

            # transposition
            if i > 1 and j > 1:
                if a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                    t = dp[i - 2][j - 2] + 1
                    if t < best:
                        best = t

            dp[i][j] = best

    return dp[n][m]

def bigram_similarity(a, b):
    """
    Manual bigram overlap ratio (Dice-like).
    No set usage; use dict counts.
    Returns float in [0,1].
    """
    a = "" if a is None else a
    b = "" if b is None else b

    if len(a) < 2 or len(b) < 2:
        return 1.0 if a == b else 0.0

    ca = {}
    cb = {}

    # count bigrams for a
    i = 0
    while i < len(a) - 1:
        bg = a[i] + a[i + 1]
        ca[bg] = ca.get(bg, 0) + 1
        i += 1

    # count bigrams for b
    j = 0
    while j < len(b) - 1:
        bg = b[j] + b[j + 1]
        cb[bg] = cb.get(bg, 0) + 1
        j += 1

    # intersection count
    inter = 0
    total_a = 0
    total_b = 0

    for k in ca:
        total_a += ca[k]
    for k in cb:
        total_b += cb[k]

    for k in ca:
        if k in cb:
            inter += ca[k] if ca[k] < cb[k] else cb[k]

    # Dice coefficient: 2*inter/(total_a+total_b)
    denom = total_a + total_b
    if denom == 0:
        return 0.0
    return (2.0 * inter) / denom

# -------------------------
# Manual sorting (merge sort) + ranking
# -------------------------

def _merge(left, right):
    merged = []
    i = 0
    j = 0
    while i < len(left) and j < len(right):
        # each item is: (key_tuple, word, freq)
        if left[i][0] <= right[j][0]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1
    while i < len(left):
        merged.append(left[i]); i += 1
    while j < len(right):
        merged.append(right[j]); j += 1
    return merged

def merge_sort(items):
    if len(items) <= 1:
        return items
    mid = len(items) // 2
    left = merge_sort(items[:mid])
    right = merge_sort(items[mid:])
    return _merge(left, right)

def rank_suggestions(input_word, candidates, max_suggestions=10,
                     max_distance=2, use_damerau=True, use_bigrams=True):
    """
    candidates: list of (word, freq)
    Returns list of suggestion strings, ranked by:
    1) edit distance (lower better)
    2) abs(length diff) (lower better)
    3) higher freq (so we sort by -freq)
    4) higher bigram similarity (so we sort by -sim)
    5) lexicographic word (tie-break)
    """
    w = "" if input_word is None else input_word

    scored = []
    for (cand, freq) in candidates:
        # distance
        d = damerau_osa(w, cand) if use_damerau else levenshtein(w, cand)
        if d > max_distance:
            continue

        len_diff = len(cand) - len(w)
        if len_diff < 0:
            len_diff = -len_diff

        sim = bigram_similarity(w, cand) if use_bigrams else 0.0

        # Key tuple: lower is better
        # For descending fields, store negative:
        key = (d, len_diff, -freq, -sim, cand)
        scored.append((key, cand, freq))

    scored = merge_sort(scored)

    out = []
    i = 0
    while i < len(scored) and i < max_suggestions:
        out.append(scored[i][1])
        i += 1
    return out

# -------------------------
# High-level autocorrect using Trie
# -------------------------

def autocorrect(trie, raw_input_word, max_suggestions=10, max_distance=2,
                normalize_persian=True, to_lower_english=False):
    w = "" if raw_input_word is None else raw_input_word.strip()
    if normalize_persian:
        w = normalize_fa(w)
    if to_lower_english:
        w = w.lower()

    # Option A (simple & correct): compare with ALL words
    candidates = trie.all_words()  # list of (word, freq)

    # Rank by multiple criteria
    return rank_suggestions(
        w, candidates,
        max_suggestions=max_suggestions,
        max_distance=max_distance,
        use_damerau=True,
        use_bigrams=True
    )

def menu():
    choose = int(input('1.Searching words\n2.Exit'))
    if choose % 2:
        language=int(input('1. فارسی' + '2.English'))
        if language % 2:    load_from_file(trie, 'PersianDictionary.txt', True, False)
        else:   load_from_file(trie, 'EnglishDictionary.txt', False, True)
        word = input('Search : ') 
        
    else:    quit()



if __name__ == '__main__':
    trie=Trie()

    # Example: duplicates => higher freq
    trie.insert(normalize_fa("سلام"))
    trie.insert(normalize_fa("سلام"))
    trie.insert(normalize_fa("سلامت"))
    trie.insert(normalize_fa("سالم"))
    trie.insert(normalize_fa("سلیم"))

    print("Autocomplete('سلا'):", [w for (w, f) in trie.autocomplete(normalize_fa("سلا"))])
    print("Autocorrect('سلال'):", autocorrect(trie, "سلال", max_suggestions=5, max_distance=2))    
    
    menu()