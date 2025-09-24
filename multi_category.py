def build_category_relations(category, sub_category):
    def is_valid(value):
        return str(value).lower() not in ["", "nan", "none"]

    relations = []
    if not category:
        return relations

    root = category[0]

    # Step 1: first sub_category if valid
    if len(sub_category) > 0 and is_valid(sub_category[0]):
        relations.append((root, sub_category[0]))

    # Step 2: category[1] if exists
    if len(category) > 1:
        relations.append((root, category[1]))

    # Step 3: second sub_category if valid
    if len(sub_category) > 1 and is_valid(sub_category[1]):
        relations.append((root, sub_category[1]))

    # Step 4: category[2] if exists
    if len(category) > 2:
        relations.append((root, category[2]))

    return relations[:3]  # limit to 3


print(build_category_relations(["Grocery & Foods", "Snacks", "Aromatic"], ["Nan"]))
