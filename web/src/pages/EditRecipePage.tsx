import { useTranslation } from "react-i18next";
import { Link, useNavigate, useParams } from "react-router";

import { updateRecipe } from "../api/recipes";
import Card from "../components/Card";
import PageHeader from "../components/PageHeader";
import RecipeForm from "../recipes/RecipeForm";
import { useRecipe } from "../recipes/useRecipe";

export default function EditRecipePage() {
  const { t } = useTranslation();
  const navigate = useNavigate();
  const id = Number(useParams().id);
  const { recipe, error } = useRecipe(id);

  if (error)
    return (
      <Card>
        <p role="alert" className="text-accent">
          {error}
        </p>
      </Card>
    );
  if (!recipe) return null;

  const title = t("recipes.editTitle", { name: recipe.name });
  return (
    <>
      <PageHeader title={title} />
      <Card>
        <RecipeForm
          title={title}
          recipe={recipe}
          save={(draft) => updateRecipe(id, draft)}
          onSaved={() => void navigate(`/recipes/${id}/`)}
          cancel={
            <Link to={`/recipes/${id}/`} className="underline">
              {t("recipes.cancel")}
            </Link>
          }
        />
      </Card>
    </>
  );
}
