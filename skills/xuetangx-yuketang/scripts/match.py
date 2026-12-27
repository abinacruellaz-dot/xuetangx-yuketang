"""Match two manually verified exercise lists. No network or browser access."""
import json
import re
import sys
from collections import Counter, defaultdict


def norm(text):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("缺少有效文本")
    return " ".join(text.split())


def aliases(answer):
    values = answer if isinstance(answer, list) else [answer]
    if not values:
        raise ValueError("缺少答案")
    return list(dict.fromkeys(map(norm, values)))


def options(row):
    result = {norm(v): k for k, v in row["options"].items()}
    if not result or len(result) != len(row["options"]):
        raise ValueError("选项不唯一")
    return result


def pair(s, t):
    keys = s["published"]
    if not isinstance(keys, list) or not keys:
        raise ValueError("未公布答案")
    other = t.get("published")
    differences = []
    if "options" in s or "options" in t:
        a, b = options(s), options(t)
        if a.keys() != b.keys() or len(keys) != len(set(keys)):
            raise ValueError("选项不一致或答案重复")
        if a != b and any(re.search(r'以上|上述|以上皆|[A-Z]和[A-Z]|all of|none of', item, re.I)
                          for item in [*a, s["stem"]]):
            raise ValueError("选项顺序可能改变语义")
        result = [b[norm(s["options"][key])] for key in keys]
        if other is not None and set(result) != set(other):
            raise ValueError("选择题答案冲突")
    else:
        n = t["blanks"]
        if n != s["blanks"] or n != len(keys) or n != t["stem"].count("____"):
            raise ValueError("空位数量不符")
        if other is not None and len(other) != n:
            raise ValueError("目标答案数量不符")
        result = []
        for i, answer in enumerate(keys):
            left = aliases(answer)
            right = aliases(other[i]) if other is not None else left
            shared = [v for v in left if v in right]
            if not shared:
                raise ValueError(f"第{i+1}空答案冲突")
            if set(left) != set(right):
                differences.append(i+1)
            result.append(shared[0])
    return result, differences


def match(data):
    index = defaultdict(list)
    for source in data["source"]:
        index[norm(source["stem"])].append(source)
    counts = Counter(norm(t["stem"]) for t in data["target"])
    for t in data["target"]:
        item = {"target": t["id"], "action": "review"}
        key = norm(t["stem"])
        if len(index[key]) != 1 or counts[key] != 1:
            item["reason"] = "题干无唯一匹配"
        else:
            src = index[key][0]
            item["source"] = src["id"]
            try:
                result, diff = pair(src, t)
                item.update(answer=result, different_aliases=diff)
                item["action"] = "candidate" if t.get("status") == "blank" and "published" not in t else "skip"
            except (KeyError, TypeError, AttributeError, ValueError) as error:
                item["reason"] = str(error)
        yield item


if __name__ == "__main__":
    print(json.dumps(list(match(json.load(sys.stdin))), ensure_ascii=False, indent=2))
