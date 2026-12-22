import { useState } from "react";
import { useTranslation } from "react-i18next";
import { Link, useNavigate, useParams } from "react-router";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { deleteRecipe } from "../api/recipes";
import { useAuth } from "../auth/context";
import Button from "../components/Button";
import Card from "../components/Card";
import Totals from "../log/Totals";
import IngredientList from "../recipes/IngredientList";
import { useRecipe } from "../recipes/useRecipe";

export default function RecipePage() {
  const { t, i18n } = useTranslation();
  const { setMe } = useAuth();
  const navigate = useNavigate();
  const id = Number(useParams().id);
  const { recipe, error: loadError } = useRecipe(id);
  const [error, setError] = useState<string | null>(null);
  const [deleting, setDeleting] = useState(false);

  const back = (
    <Link to="/recipes/" className="underline">
      {t("recipes.back")}
    </Link>
  );

  async function remove() {
    setDeleting(true);
    try {
      const { status, data } = await deleteRecipe(id);
      if (status === 401) return setMe(null);
      if (status === 204) return void navigate("/recipes/");
      setError(errorDetail(data));
    } catch {
      setError(GENERIC_ERROR);
    } finally {
      setDeleting(false);
    }
  }

  if (loadError)
    return (
      <Card>
        <p role="alert" className="mb-3 text-red-700">
          {loadError}
        </p>
        {back}
      </Card>
    );
  if (!recipe) return null;

  const servings = new Intl.NumberFormat(i18n.resolvedLanguage, {
    maximumFractionDigits: 2,
  }).format(recipe.servings);
  const incomplete = recipe.incomplete;

  return (
    <Card title={recipe.name}>
      {recipe.deleted && <p className="mb-3">{t("recipes.deleted")}</p>}
      <p className="mb-3">{t("recipes.yields", { value: servings })}</p>
      <div className="mb-4 flex flex-col gap-1">
        <Totals
          label={t("recipes.perServing")}
          totals={{ ...recipe.per_serving, incomplete }}
        />
        <Totals
          label={t("recipes.total")}
          totals={{ ...recipe.total, incomplete }}
        />
      </div>
      <h2 className="mb-2 font-semibold">{t("recipes.ingredients")}</h2>
      <div className="mb-4">
        <IngredientList ingredients={recipe.ingredients} />
      </div>
      {recipe.notes && (
        <>
          <h2 className="mb-2 font-semibold">{t("recipes.notes")}</h2>
          <p className="mb-4 whitespace-pre-wrap">{recipe.notes}</p>
        </>
      )}
      {error && (
        <p role="alert" className="mb-3 text-red-700">
          {error}
        </p>
      )}
      <div className="flex flex-wrap items-center gap-3">
        {back}
        {!recipe.deleted && (
          <>
            <Link to={`/recipes/${id}/edit/`} className="underline">
              {t("recipes.edit")}
            </Link>
            <Button
              variant="secondary"
              disabled={deleting}
              onClick={() => void remove()}
            >
              {t("recipes.delete")}
            </Button>
          </>
        )}
      </div>
    </Card>
  );
}
