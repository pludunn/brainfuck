from sys import stdin, stdout

__all__ = ["compile", "execute"]


def _matching_brackets(brainfuck: str) -> dict[int, int]:
    matches: dict[int, int] = {}
    openings: list[int] = []
    for position, instruction in enumerate(brainfuck):
        if instruction == "[":
            openings.append(position)
        elif instruction == "]":
            if not openings:
                raise ValueError("Unmatched ']'")
            opening = openings.pop()
            matches[opening] = position
            matches[position] = opening
    if openings:
        raise ValueError("Unmatched '['")
    return matches


def execute(brainfuck: str) -> None:
    data = [0] * 4096
    pointer = 0
    matches = _matching_brackets(brainfuck)
    position = 0
    while position < len(brainfuck):
        match brainfuck[position]:
            case ">":
                pointer = (pointer + 1) % len(data)
            case "<":
                pointer = (pointer - 1) % len(data)
            case "+":
                data[pointer] = (data[pointer] + 1) % 256
            case "-":
                data[pointer] = (data[pointer] - 1) % 256
            case ".":
                stdout.write(chr(data[pointer]))
            case ",":
                value = stdin.read(1)
                data[pointer] = ord(value) if value else 0
            case "[":
                if data[pointer] == 0:
                    position = matches[position]
            case "]":
                if data[pointer] != 0:
                    position = matches[position]
        position += 1


def compile(brainfuck: str) -> str:
    _matching_brackets(brainfuck)
    result = [
        "from sys import stdin,stdout",
        "data=[0]*4096",
        "pointer=0",
    ]
    tabs = 0

    def writeline(line: str) -> None:
        result.append("    " * tabs + line)

    for i in brainfuck:
        match i:
            case ">":
                writeline("pointer+=1")
                writeline("pointer%=4096")
            case "<":
                writeline("pointer-=1")
                writeline("pointer%=4096")
            case "+":
                writeline("data[pointer]+=1")
                writeline("data[pointer]%=256")
            case "-":
                writeline("data[pointer]-=1")
                writeline("data[pointer]%=256")
            case ".":
                writeline("stdout.write(chr(data[pointer]))")
            case ",":
                writeline("value=stdin.read(1)")
                writeline("data[pointer]=ord(value) if value else 0")
            case "[":
                writeline("while data[pointer]!=0:")
                tabs += 1
                writeline("pass")
            case "]":
                tabs -= 1
    return "\n".join(result)
