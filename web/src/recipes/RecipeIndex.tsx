import { useTranslation } from "react-i18next";
import { Link } from "react-router";

import type { RecipeSummary } from "../api/recipes";

type Group = { letter: string; recipes: RecipeSummary[] };

/** Sorted recipes in groups by first letter. */
function byLetter(recipes: RecipeSummary[], language?: string): Group[] {
  const collator = new Intl.Collator(language, { sensitivity: "base" });
  const sorted = [...recipes].sort((a, b) => collator.compare(a.name, b.name));
  const groups: Group[] = [];
  for (const recipe of sorted) {
    // The first code point, so an emoji is not split in half.
    const [char = ""] = recipe.name.trim();
    const first = char.toLocaleUpperCase(language);
    // É files under E, but Ñ stays apart where the language says so.
    const plain = [...first.normalize("NFD")][0] ?? "";
    const letter = collator.compare(plain, first) === 0 ? plain : first;
    const last = groups.at(-1);
    if (last && collator.compare(last.letter, letter) === 0)
      last.recipes.push(recipe);
    else groups.push({ letter, recipes: [recipe] });
  }
  return groups;
}

/** The recipes as a cookbook index: two columns of names under their letters. */
export default function RecipeIndex({ recipes }: { recipes: RecipeSummary[] }) {
  const { t, i18n } = useTranslation();

  return (
    <div className="columns-[2_380px] gap-x-14 pt-2">
      {byLetter(recipes, i18n.resolvedLanguage).map(({ letter, recipes }) => (
        <section key={letter} className="break-inside-avoid pt-5">
          <h2 className="mb-1 font-serif text-[40px] leading-none text-accent italic">
            {letter}
          </h2>
          <ul>
            {recipes.map((recipe) => (
              <li key={recipe.id} className="border-b border-rule-soft">
                <Link
                  to={`/recipes/${recipe.id}/`}
                  className="flex min-h-11 items-baseline gap-2 py-3 hover:text-accent"
                >
                  <span className="min-w-0 font-serif text-[22px] break-words">
                    {recipe.name}
                  </span>
                  {recipe.incomplete && (
                    <>
                      {" "}
                      <span
                        aria-hidden="true"
                        className="flex-1 -translate-y-1 border-b border-dotted border-muted"
                      />
                      <span className="text-sm font-semibold whitespace-nowrap text-accent">
                        {t("log.incomplete")}
                      </span>
                    </>
                  )}
                </Link>
              </li>
            ))}
          </ul>
        </section>
      ))}
    </div>
  );
}
