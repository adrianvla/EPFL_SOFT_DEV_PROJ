
# This is a sample Python script.

# Press ⌃F5 to execute it or replace it with your code.
# Press Double ⇧ to search everywhere for classes, files, tool windows, actions, and settings.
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
    print_hi('PyCharm')

# See PyCharm help at https://www.jetbrains.com/help/pycharm/

from ask_the_oracle import Oracle

oracle = Oracle()
answer = oracle.ask("Will my experiment work?")
print(answer)