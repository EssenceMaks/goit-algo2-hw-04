class TrieNode:
    def __init__(self):
        self.children = {}
        self.value = None


class Trie:
    """Базове префіксне дерево з операціями put / get / delete та пошуком за префіксом."""

    def __init__(self):
        self.root = TrieNode()
        self.size = 0

    def put(self, key, value=None):
        if not isinstance(key, str) or not key:
            raise TypeError(f"Illegal argument for put: key = {key} must be a non-empty string")
        current = self.root
        for char in key:
            if char not in current.children:
                current.children[char] = TrieNode()
            current = current.children[char]
        if current.value is None:
            self.size += 1
        current.value = value

    def get(self, key):
        if not isinstance(key, str) or not key:
            raise TypeError(f"Illegal argument for get: key = {key} must be a non-empty string")
        current = self.root
        for char in key:
            if char not in current.children:
                return None
            current = current.children[char]
        return current.value

    def delete(self, key):
        if not isinstance(key, str) or not key:
            raise TypeError(f"Illegal argument for delete: key = {key} must be a non-empty string")

        def _delete(node, key, depth):
            if depth == len(key):
                if node.value is None:
                    return False
                node.value = None
                self.size -= 1
                return len(node.children) == 0
            char = key[depth]
            child = node.children.get(char)
            if child and _delete(child, key, depth + 1):
                del node.children[char]
                return len(node.children) == 0 and node.value is None
            return False

        return _delete(self.root, key, 0)

    def is_empty(self):
        return self.size == 0

    def longest_prefix_of(self, s):
        if not isinstance(s, str) or not s:
            raise TypeError(f"Illegal argument for longestPrefixOf: s = {s} must be a non-empty string")
        current = self.root
        longest_prefix = ""
        current_prefix = ""
        for char in s:
            if char not in current.children:
                break
            current = current.children[char]
            current_prefix += char
            if current.value is not None:
                longest_prefix = current_prefix
        return longest_prefix

    def keys_with_prefix(self, prefix):
        if not isinstance(prefix, str):
            raise TypeError(f"Illegal argument for keysWithPrefix: prefix = {prefix} must be a string")
        current = self.root
        for char in prefix:
            if char not in current.children:
                return []
            current = current.children[char]

        result = []

        def _collect(node, path):
            if node.value is not None:
                result.append(path)
            for char, child in node.children.items():
                _collect(child, path + char)

        _collect(current, prefix)
        return result

    def keys(self):
        return self.keys_with_prefix("")
