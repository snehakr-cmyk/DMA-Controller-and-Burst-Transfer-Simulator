
# ========================================
# AUTOMATED DMA BURST SIZE TESTING
# ========================================

source_data = [11, 22, 33, 44, 55, 66, 77, 88, 99, 100]

burst_sizes = [1, 2, 3, 4, 5, 10]

PIO_CYCLES_PER_ITEM = 7
DMA_SETUP_CYCLES = 10
DMA_BUS_GRANT_CYCLES = 2
DMA_BURST_OVERHEAD = 3
DMA_TRANSFER_CYCLES_PER_ITEM = 1
DMA_INTERRUPT_CYCLES = 5


def test_dma_burst(source, burst_size):

    ram = [0] * len(source)

    if burst_size <= 0:
        return False, 0, ram

    transfer_count = len(source)

    number_of_bursts = (
        (transfer_count + burst_size - 1) // burst_size
    )

    for burst_number in range(number_of_bursts):

        start = burst_number * burst_size
        end = min(start + burst_size, transfer_count)

        for index in range(start, end):
            ram[index] = source[index]

    success = ram == source

    return success, number_of_bursts, ram


# ========================================
# RUN ALL TEST CASES
# ========================================

print("=" * 65)
print("DMA AUTOMATED BURST SIZE TESTING")
print("=" * 65)

print("\nSource Data:", source_data)

pio_cycles = len(source_data) * PIO_CYCLES_PER_ITEM

print("\nPIO Total Cycles:", pio_cycles)

print("\nTEST RESULTS")
print("-" * 65)

print(
    f"{'Burst':<10}"
    f"{'Bursts':<10}"
    f"{'DMA Cycles':<15}"
    f"{'Improvement':<15}"
    f"{'Verification'}"
)

print("-" * 65)

all_tests_passed = True

for burst_size in burst_sizes:

    success, number_of_bursts, ram = test_dma_burst(
        source_data,
        burst_size
    )

    dma_cycles = (
        DMA_SETUP_CYCLES
        + number_of_bursts * DMA_BUS_GRANT_CYCLES
        + number_of_bursts * DMA_BURST_OVERHEAD
        + len(source_data) * DMA_TRANSFER_CYCLES_PER_ITEM
        + DMA_INTERRUPT_CYCLES
    )

    improvement = (
        (pio_cycles - dma_cycles) / pio_cycles * 100
    )

    status = "PASS" if success else "FAIL"

    if not success:
        all_tests_passed = False

    print(
        f"{burst_size:<10}"
        f"{number_of_bursts:<10}"
        f"{dma_cycles:<15}"
        f"{improvement:>8.2f}%       "
        f"{status}"
    )

print("-" * 65)

print("\nFINAL TEST SUMMARY")

if all_tests_passed:
    print("All burst size tests passed!")
else:
    print("One or more burst size tests failed.")

print("\nTesting completed.")
