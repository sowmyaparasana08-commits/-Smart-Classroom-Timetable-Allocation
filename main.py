def allocate_timetable(courses, rooms, periods, existing_allocations=None):
    """
    Allocates courses to rooms and periods using lists and tuples.

    Data formats:
    - courses: list of tuples -> (course_id, course_name, instructor, student_count)
    - rooms: list of tuples -> (room_id, capacity)
    - periods: list of tuples -> (day, slot_label)
    - existing_allocations: optional list of tuples -> (course_id, room_id, period_tuple)
    """
    if existing_allocations is None:
        existing_allocations = []

    room_capacities = {room_id: cap for room_id, cap in rooms}
    course_lookup = {c_id: (c_name, instructor, students) for c_id, c_name, instructor, students in courses}

    # Track occupied slots: (room_id, period) -> course_id and (instructor, period) -> course_id
    room_busy = {}
    instructor_busy = {}
    clashes = []
    allocated = []
    unallocated = []

    # Validate any pre-existing allocations and detect clashes
    for c_id, r_id, period in existing_allocations:
        if c_id not in course_lookup:
            clashes.append(f"Pre-allocation error: Unknown course '{c_id}' in room '{r_id}' at {period}.")
            continue
        if r_id not in room_capacities:
            clashes.append(f"Pre-allocation error: Unknown room '{r_id}' for course '{c_id}' at {period}.")
            continue
        if period not in periods:
            clashes.append(f"Pre-allocation error: Invalid period {period} for course '{c_id}'.")
            continue

        _, instructor, students = course_lookup[c_id]
        capacity = room_capacities[r_id]

        if students > capacity:
            clashes.append(
                f"Capacity clash on {c_id} ({students} students) in {r_id} (capacity {capacity}) at {period}."
            )

        room_key = (r_id, period)
        inst_key = (instructor, period)

        if room_key in room_busy:
            clashes.append(
                f"Room clash at {period} in {r_id}: '{room_busy[room_key]}' and '{c_id}' overlap."
            )
        else:
            room_busy[room_key] = c_id

        if inst_key in instructor_busy:
            clashes.append(
                f"Instructor clash at {period} for {instructor}: '{instructor_busy[inst_key]}' and '{c_id}' overlap."
            )
        else:
            instructor_busy[inst_key] = c_id

        allocated.append((c_id, r_id, period))

    allocated_course_ids = {item[0] for item in allocated}

    # Attempt to allocate remaining courses
    for c_id, c_name, instructor, students in courses:
        if c_id in allocated_course_ids:
            continue

        suitable_rooms = [(r_id, cap) for r_id, cap in rooms if cap >= students]
        if not suitable_rooms:
            unallocated.append(
                (c_id, c_name, f"No room has capacity >= {students} students.")
            )
            continue

        # Sort suitable rooms by smallest sufficient capacity first (best-fit)
        suitable_rooms.sort(key=lambda x: x[1])

        placed = False
        for period in periods:
            if (instructor, period) in instructor_busy:
                continue

            for r_id, _ in suitable_rooms:
                if (r_id, period) not in room_busy:
                    room_busy[(r_id, period)] = c_id
                    instructor_busy[(instructor, period)] = c_id
                    allocated.append((c_id, r_id, period))
                    placed = True
                    break

            if placed:
                break

        if not placed:
            unallocated.append(
                (c_id, c_name, "No clash-free room and period slot available.")
            )

    all_accommodated = (len(unallocated) == 0) and (len(clashes) == 0)

    # Display Timetable Audit Report
    print("=" * 72)
    print("SMART CLASSROOM TIMETABLE ALLOCATION REPORT")
    print("=" * 72)

    print("\n1. ALLOCATED SCHEDULE:")
    if not allocated:
        print("  None")
    else:
        for c_id, r_id, period in allocated:
            c_name, instructor, students = course_lookup[c_id]
            cap = room_capacities[r_id]
            day, slot = period
            print(
                f"  {day:<9} | {slot:<11} | Room: {r_id:<6} (Cap: {cap:>2}) | "
                f"{c_id}: {c_name} ({students} std) | Inst: {instructor}"
            )

    print("\n2. CLASHES & CONSTRAINT VIOLATIONS:")
    if not clashes:
        print("  No clashes detected.")
    else:
        for issue in clashes:
            print(f"  [CLASH] {issue}")

    print("\n3. UNALLOCATED COURSES:")
    if not unallocated:
        print("  None")
    else:
        for c_id, c_name, reason in unallocated:
            print(f"  [UNALLOCATED] {c_id} ({c_name}): {reason}")

    print("-" * 72)
    if all_accommodated:
        print("RESULT: ALL COURSES CAN BE ACCOMMODATED WITHOUT CLASHES.")
    else:
        print("RESULT: NOT ALL COURSES CAN BE ACCOMMODATED UNDER CURRENT CONSTRAINTS.")
    print("=" * 72)

    return {
        "all_accommodated": all_accommodated,
        "allocated": allocated,
        "clashes": clashes,
        "unallocated": unallocated,
    }


if __name__ == "__main__":
    # Courses: (course_id, course_name, instructor, student_count)
    course_list = [
        ("CS101", "Python Programming", "Dr. Rao", 55),
        ("CS102", "Data Structures", "Dr. Rao", 50),
        ("MA101", "Discrete Math", "Prof. Nair", 65),
        ("PH101", "Applied Physics", "Dr. Verma", 40),
        ("EC101", "Digital Logic", "Prof. Das", 45),
    ]

    # Rooms: (room_id, capacity)
    room_list = [
        ("R101", 45),
        ("R102", 60),
        ("R103", 70),
    ]

    # Periods: (day, time_slot)
    period_list = [
        ("Monday", "09:00-10:00"),
        ("Monday", "10:00-11:00"),
        ("Tuesday", "09:00-10:00"),
    ]

    # Optional pre-assigned entries to test clash detection: (course_id, room_id, period)
    pre_assigned = [
        ("CS101", "R102", ("Monday", "09:00-10:00")),
        ("MA101", "R102", ("Monday", "09:00-10:00")),  # Room clash with CS101 in R102
    ]

    allocate_timetable(course_list, room_list, period_list, pre_assigned)
