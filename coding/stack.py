"""Stack. Worked solutions. Status: not run.

Pattern: last in, first out. Use it when the most recent open thing must close first,
or when you need "the next item greater than this one".
"""

PAIRS = {")": "(", "]": "[", "}": "{"}


def valid_brackets(s):
    """True if every bracket closes in the right order.

    Pattern: push openers, pop and match on closers.
    Cost: O(n).
    Cold variant: return the index of the first bad bracket, or -1.
    """
    stack = []
    for ch in s:
        if ch in "([{":
            stack.append(ch)
        elif ch in PAIRS:
            if not stack or stack.pop() != PAIRS[ch]:
                return False
    return not stack


def days_until_warmer(temps):
    """For each day, how many days until a warmer one (0 if never).

    Pattern: monotonic stack of indexes with falling temperatures; a warmer day resolves them.
    Cost: O(n), each index pushed and popped once.
    Cold variant: for each pod's CPU sample, the next minute with a higher reading.
    """
    out = [0] * len(temps)
    stack = []
    for i, t in enumerate(temps):
        while stack and temps[stack[-1]] < t:
            j = stack.pop()
            out[j] = i - j
        stack.append(i)
    return out


def eval_rpn(tokens):
    """Evaluate reverse Polish notation with + - * and integer division towards zero.

    Pattern: numbers push; operators pop two, push the result.
    Cost: O(n).
    Cold variant: evaluate a normal infix string with + and * (two stacks).
    """
    stack = []
    for tok in tokens:
        if tok in "+-*/" and len(tok) == 1:
            b, a = stack.pop(), stack.pop()
            if tok == "+":
                stack.append(a + b)
            elif tok == "-":
                stack.append(a - b)
            elif tok == "*":
                stack.append(a * b)
            else:
                stack.append(int(a / b))
        else:
            stack.append(int(tok))
    return stack[-1]
