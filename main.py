import sys
from src.interpreter import Interpreter


def main():
    interpreter = Interpreter()
    print("Lambda Calculus Interpreter")
    for line in sys.stdin:
        try:
            code = line.strip()
            if not code:
                continue
            for step in interpreter.interpret(code):
                print(step)
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    main()

