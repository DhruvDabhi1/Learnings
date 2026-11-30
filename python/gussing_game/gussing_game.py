import random

print("\n\tWelcome to the Guessing Game!\n")
print("\tGuess a number between 1 and 10, in 3 attempts\n")

ran = random.randint(1, 10)

for i in range(3):
    
    number = int(input("Enter your guess: "))
    if number == ran:
        print("You got the point good job!, well done!")
        break
    else:
        print("You got it wrong, try again!")