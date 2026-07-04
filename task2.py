import sys
from trie import Trie

# Налаштування кодування для виводу UTF-8 символів у консоль
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


class Homework(Trie):
    def count_words_with_suffix(self, pattern) -> int:
        if not isinstance(pattern, str):
            raise TypeError(f"pattern має бути рядком, отримано {type(pattern).__name__}")

        count = 0
        # префіксне дерево не індексує суфікси, тож обходимо всі повні слова
        stack = [(self.root, "")]
        while stack:
            node, word = stack.pop()
            if node.value is not None and word.endswith(pattern):
                count += 1
            for char, child in node.children.items():
                stack.append((child, word + char))
        return count

    def has_prefix(self, prefix) -> bool:
        if not isinstance(prefix, str):
            raise TypeError(f"prefix має бути рядком, отримано {type(prefix).__name__}")

        current = self.root
        for char in prefix:
            if char not in current.children:
                return False
            current = current.children[char]
        return True


if __name__ == "__main__":
    trie = Homework()
    words = ["apple", "application", "banana", "cat"]
    for i, word in enumerate(words):
        trie.put(word, i)

    # Перевірка кількості слів, що закінчуються на заданий суфікс
    assert trie.count_words_with_suffix("e") == 1  # apple
    assert trie.count_words_with_suffix("ion") == 1  # application
    assert trie.count_words_with_suffix("a") == 1  # banana
    assert trie.count_words_with_suffix("at") == 1  # cat

    # Перевірка наявності префікса
    assert trie.has_prefix("app") == True  # apple, application
    assert trie.has_prefix("bat") == False
    assert trie.has_prefix("ban") == True  # banana
    assert trie.has_prefix("ca") == True  # cat

    print("Усі перевірки пройдено успішно!")
