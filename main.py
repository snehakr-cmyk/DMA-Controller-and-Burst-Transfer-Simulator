
from pathlib import Path
from datetime import datetime
import hashlib

# ========================================
# 1. PROJECT CONFIGURATION
# ========================================

source_data = [11, 22, 33, 44, 55, 66, 77, 88, 99, 100]

ram = [0] * 10

source_address = 1000
destination_address = 2000

burst_size = int(input("\nEnter burst size: "))
transfer_count = int(input("Enter transfer count: "))

project_folder = Path(__file__).parent
evidence_folder = project_folder / "Evidence"

evidence_folder.mkdir(exist_ok=True)

original_file = evidence_folder / "original_evidence.txt"
transferred_file = evidence_folder / "transferred_evidence.txt"
log_file = evidence_folder / "evidence_log.txt"
if not original_file.exists():
    original_file.write_text(
        "\n".join(str(value) for value in source_data) + "\n",
        encoding="utf-8"
    )
# ========================================
# 2. SHA-256 HASH FUNCTION
# ========================================

def calculate_sha256(file_path):

    content = file_path.read_text(encoding="utf-8-sig")

    lines = [
        line.strip()
        for line in content.splitlines()
        if line.strip()
    ]

    normalized_content = "\n".join(lines)

    return hashlib.sha256(
        normalized_content.encode("utf-8")
    ).hexdigest()


# ========================================
# 3. DMA TRANSFER FUNCTION
# ========================================

def dma_transfer(source, destination, burst_size, transfer_count):

    if burst_size <= 0:
        print("ERROR: Burst size must be greater than zero.")
        return False

    if transfer_count < 0 or transfer_count > len(source):
        print("ERROR: Invalid transfer count.")
        return False

    if transfer_count > len(destination):
        print("ERROR: Destination RAM capacity exceeded.")
        return False

    print("\nDMA Transfer Started!")

    print("Current State: IDLE")
    print("Current State: SETUP")

    number_of_bursts = (
        (transfer_count + burst_size - 1) // burst_size
    )

    # Request the bus and transfer each burst.

    for burst_number in range(number_of_bursts):

        start = burst_number * burst_size
        end = min(start + burst_size, transfer_count)

        print("\nCurrent State: REQUEST_BUS")
        print("DMA Controller requesting system bus...")

        print("System bus granted to DMA controller.")

        print("Current State: TRANSFER")

        print(
            f"Transferring items: {start + 1} to {end}"
        )

        for index in range(start, end):

            destination[index] = source[index]

    print("\nCurrent State: INTERRUPT")
    print("DMA Transfer Completed!")

    print("Current State: COMPLETE")

    return True


# ========================================
# 4. DISPLAY PROJECT INFORMATION
# ========================================

print("========================================")
print("DMA Controller and Burst Transfer Simulator")
print("========================================")

print("\nSource Data:", source_data)
print("Total Data Items:", len(source_data))

print("\nInitial RAM:", ram)

print("\nDMA Configuration Registers:")
print("Source Address:", source_address)
print("Destination Address:", destination_address)
print("Transfer Count:", transfer_count)
print("Burst Size:", burst_size)

print("\nDMA Controller States:")
print("IDLE")
print("SETUP")
print("REQUEST_BUS")
print("TRANSFER")
print("INTERRUPT")
print("COMPLETE")


# ========================================
# 5. EXECUTE DMA TRANSFER
# ========================================

number_of_bursts = 0

transfer_success = dma_transfer(
    source_data,
    ram,
    burst_size,
    transfer_count
)

if transfer_success:

    number_of_bursts = (
        (transfer_count + burst_size - 1) // burst_size
    )


# ========================================
# 6. VERIFY TRANSFERRED DATA
# ========================================

verification_success = (
    transfer_success
    and source_data[:transfer_count] == ram[:transfer_count]
)

print("\nFinal RAM:", ram)

print("\nVerification:", "SUCCESS" if verification_success else "FAILED")

if verification_success:
    print("All data transferred correctly!")
else:
    print("Data mismatch or transfer error detected.")


# ========================================
# 7. SAVE TRANSFERRED EVIDENCE
# ========================================

if verification_success:

    transferred_content = "\n".join(
        str(value) for value in ram[:transfer_count]
    )

    transferred_file.write_text(
        transferred_content + "\n",
        encoding="utf-8"
    )

    print("\nTransferred evidence saved successfully!")


# ========================================
# 8. PIO VS DMA PERFORMANCE COMPARISON
# ========================================

if verification_success:

    PIO_CYCLES_PER_ITEM = 7

    DMA_SETUP_CYCLES = 10
    DMA_BUS_GRANT_CYCLES = 2
    DMA_BURST_OVERHEAD = 3
    DMA_TRANSFER_CYCLES_PER_ITEM = 1
    DMA_INTERRUPT_CYCLES = 5

    pio_total_cycles = (
        transfer_count * PIO_CYCLES_PER_ITEM
    )

    dma_total_cycles = (
        DMA_SETUP_CYCLES
        + number_of_bursts * DMA_BUS_GRANT_CYCLES
        + number_of_bursts * DMA_BURST_OVERHEAD
        + transfer_count * DMA_TRANSFER_CYCLES_PER_ITEM
        + DMA_INTERRUPT_CYCLES
    )

    performance_improvement = (
        (pio_total_cycles - dma_total_cycles)
        / pio_total_cycles * 100
        if pio_total_cycles > 0 else 0
    )

    print("\nCPU vs DMA Performance Comparison:")

    print("Number of Bursts:", number_of_bursts)

    print("PIO Total Cycles:", pio_total_cycles)

    print("DMA Total Cycles:", dma_total_cycles)

    print(
        "Performance Improvement:",
        round(performance_improvement, 2), "%"
    )

    # CPU activity comparison

    PIO_CPU_ACTIVE_PER_ITEM = 5

    pio_cpu_active = (
        transfer_count * PIO_CPU_ACTIVE_PER_ITEM
    )

    dma_cpu_active = (
        DMA_SETUP_CYCLES + DMA_INTERRUPT_CYCLES
    )

    print("\nCPU Activity Comparison:")

    print("PIO CPU Active Cycles:", pio_cpu_active)

    print("DMA CPU Active Cycles:", dma_cpu_active)


# ========================================
# 9. FORENSIC SHA-256 INTEGRITY CHECK
# ========================================

integrity_status = "NOT CHECKED"

original_hash = "Not calculated"
transferred_hash = "Not calculated"

print("\nSHA-256 Evidence Integrity Verification:")

if (
    verification_success
    and original_file.exists()
    and transferred_file.exists()
):

    original_hash = calculate_sha256(original_file)

    transferred_hash = calculate_sha256(transferred_file)

    print("Original Evidence Hash:", original_hash)

    print("Transferred Evidence Hash:", transferred_hash)

    if original_hash == transferred_hash:

        integrity_status = "PASS"

        print("\nEvidence Integrity: PASS")

        print("Both evidence files have matching contents.")

    else:

        integrity_status = "FAIL"

        print("\nEvidence Integrity: FAIL")

        print("Evidence modification detected!")

else:

    print("\nEvidence Integrity: NOT CHECKED")

    print("Transfer failed or an evidence file is missing.")


# ========================================
# 10. FORENSIC EVIDENCE LOG
# ========================================

log_content = f"""
========================================
DMA FORENSIC EVIDENCE LOG
========================================

Date and Time:
{datetime.now().astimezone().isoformat()}

Source Address: {source_address}
Destination Address: {destination_address}

Transfer Count: {transfer_count}
Burst Size: {burst_size}
Number of Bursts: {number_of_bursts}

Transfer Verification:
{"SUCCESS" if verification_success else "FAILED"}

Original Evidence SHA-256:
{original_hash}

Transferred Evidence SHA-256:
{transferred_hash}

Evidence Integrity:
{integrity_status}

========================================
END OF EVIDENCE LOG
========================================
"""

log_file.write_text(log_content, encoding="utf-8")

print("\nForensic evidence log created successfully!")

print("File:", log_file)

print("\n========================================")
print("End of DMA Simulation")
print("========================================")
