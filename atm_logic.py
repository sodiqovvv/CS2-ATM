class ATMLogic:
    MAX_WITHDRAWAL = 10000000
    DENOMINATIONS = [200000, 100000, 50000, 20000, 10000, 5000, 2000, 1000]

    @staticmethod
    def calculate_notes(amount, stock):
        if amount > ATMLogic.MAX_WITHDRAWAL:
            return None, "Maximum withdrawal limit is 10,000,000 UZS."

        if amount <= 0:
            return None, "Invalid amount."

        if amount % 1000 != 0:
            return None, "Amount must be a multiple of 1,000 UZS."

        dispensed = {}
        remaining_amount = amount

        # Greedy algorithm
        for denom in ATMLogic.DENOMINATIONS:
            if remaining_amount >= denom:
                needed = remaining_amount // denom
                available = stock.get(denom, 0)
                used = min(needed, available)

                if used > 0:
                    dispensed[denom] = used
                    remaining_amount -= used * denom

        if remaining_amount == 0:
            return dispensed, None
        else:
            return None, "Insufficient funds in ATM or unable to dispense exact amount with available notes."

if __name__ == "__main__":
    # Test cases
    stock = {200000: 5, 100000: 10, 50000: 20, 20000: 50, 10000: 100, 5000: 200, 2000: 500, 1000: 1000}

    # Success case
    res, err = ATMLogic.calculate_notes(157000, stock)
    print(f"157000: {res} (Error: {err})")

    # Limit case
    res, err = ATMLogic.calculate_notes(11000000, stock)
    print(f"11000000: {res} (Error: {err})")

    # Insufficient stock case
    small_stock = {100000: 1}
    res, err = ATMLogic.calculate_notes(150000, small_stock)
    print(f"150000 with small stock: {res} (Error: {err})")
