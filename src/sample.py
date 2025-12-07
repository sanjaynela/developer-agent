def calculate_total(prices):
    total = 0
    for p in prices:
        total += p
    return total

def main():
    items = [10, 20, 30, "40"] # Intentional bug: string in list of numbers
    print("Total:", calculate_total(items))
    
    unused_var = 100 # Intentional unused variable

if __name__ == "__main__":
    main()
