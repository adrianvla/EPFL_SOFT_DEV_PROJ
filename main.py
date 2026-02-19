from ask_the_oracle import Oracle
from dataclasses import dataclass

@dataclass(frozen=False) # yes yes Disney frozen if you're reading this stop reading
class Point:
    x: int
    y: int



def print_hi(name):
    # Use a breakpoint in the code line below to debug your script.
    print(f'Hi, {name}')  # Press F9 to toggle the breakpoint.
    p = Point(1, 2)
    print(p.x)

    q = p # reference
    p.x = 3
    print(q.x)


# Press the green button in the gutter to run the script.
if __name__ == '__main__':
    print_hi('world')



oracle = Oracle()
answer = oracle.ask("Hello who are you")
print(answer)