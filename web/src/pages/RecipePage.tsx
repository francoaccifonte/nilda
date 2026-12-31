import { useState } from "react";
import { useTranslation } from "react-i18next";
import { Link, useNavigate, useParams } from "react-router";

import { errorDetail, GENERIC_ERROR } from "../api/errors";
import { deleteRecipe } from "../api/recipes";
import { useAuth } from "../auth/context";
import Button from "../components/Button";
import Card from "../components/Card";
import PageHeader from "../components/PageHeader";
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
    <Link to="/recipes/" className="flex min-h-11 items-center underline">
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
        <p role="alert" className="mb-3 text-accent">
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
    <>
      <PageHeader
        eyebrow={t("log.recipe")}
        title={recipe.name}
        actions={
          <>
            {back}
            {!recipe.deleted && (
              <>
                <Link
                  to={`/recipes/${id}/edit/`}
                  className="flex min-h-11 items-center underline"
                >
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
          </>
        }
      />
      {error && (
        <p role="alert" className="mt-3 text-accent">
          {error}
        </p>
      )}
      {recipe.deleted && <p className="mt-3">{t("recipes.deleted")}</p>}
      <p className="mt-3 text-[13px] text-muted">
        {t("recipes.yields", { value: servings })}
      </p>
      <Card title={t("recipes.perServing")}>
        <Totals
          label={t("recipes.perServing")}
          totals={{ ...recipe.per_serving, incomplete }}
        />
      </Card>
      <Card title={t("recipes.total")}>
        <Totals
          label={t("recipes.total")}
          totals={{ ...recipe.total, incomplete }}
        />
      </Card>
      <Card title={t("recipes.ingredients")}>
        <IngredientList ingredients={recipe.ingredients} />
      </Card>
      {recipe.notes && (
        <Card title={t("recipes.notes")}>
          <p className="whitespace-pre-wrap">{recipe.notes}</p>
        </Card>
      )}
    </>
  );
}
