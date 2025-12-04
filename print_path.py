import os

def print_moves(moves, student_name, output_file):
    script_dir = os.path.dirname(os.path.abspath(__file__))
    filename = os.path.join(
        script_dir, 
        f"{output_file}_output.txt"
    )

    # Build formatted output
    output_lines = []
    output_lines.append("==========================================================")
    output_lines.append(f"Student: {student_name}")
    output_lines.append("Project: Graph Traversal – Move Output")
    output_lines.append("==========================================================")

    if not moves:
        output_lines.append("❌ No moves found.")
        output_lines.append("==========================================================\n")
        result = "\n".join(output_lines)
        print(result)
        with open(filename, "w") as f:
            f.write(result)
        print(f"📁 Output saved to {filename}\n")
        return

    # Header
    output_lines.append("╔════════╦════════════╗")
    output_lines.append("║ Step   ║ Move       ║")
    output_lines.append("╠════════╬════════════╣")

    # Rows
    for i, move in enumerate(moves, start=1):
        output_lines.append(f"║  {i:<6}║  {move:<10}║")

    # Footer
    output_lines.append("╚════════╩════════════╝")
    output_lines.append(f"Total moves: {len(moves)}")
    output_lines.append("==========================================================\n")

    # Combine and save
    result = "\n".join(output_lines)
    print(result)
    with open(filename, "w", encoding="utf-8") as f:
        f.write(result)