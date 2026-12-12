from fractions import Fraction


def _match_recipe(recipe, selected):
    available = []
    missing = []
    for ingredient in recipe["ingredients"]:
        if ingredient["id"] in selected:
            available.append(ingredient)
        else:
            missing.append(ingredient)
    if not available:
        return None

    ratio = Fraction(len(available), len(recipe["ingredients"]))
    return ratio, {
        **recipe,
        "percentage": round(float(ratio * 100), 1),
        "available_ingredients": available,
        "missing_ingredients": missing,
    }


def match_recipes(recipes, selected_ids):
    """Возвращает рецепты в порядке убывания доли совпавших ингредиентов."""
    selected = set(selected_ids)
    if not selected:
        raise ValueError("Выберите хотя бы один имеющийся продукт.")

    results = []
    for recipe in recipes:
        match = _match_recipe(recipe, selected)
        if match is not None:
            results.append(match)

    # При равных процентах на экране порядок всё ещё зависит от точной доли.
    results.sort(key=lambda item: (-item[0], item[1]["name"], item[1]["id"]))
    return [result for _, result in results]
