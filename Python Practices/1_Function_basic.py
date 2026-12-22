marks={"math": 80, "physics": 65, "chem": 90}

def passedSubjects(marks: dict, cutoff: int) -> list:
    passed_subjects=[]
    for m in marks:  # noqa: PLC0206
        if marks[m] >= cutoff:
            passed_subjects.append(m)
    return passed_subjects


print(passedSubjects(marks, 70))