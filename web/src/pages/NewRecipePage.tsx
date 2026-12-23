import { useTranslation } from "react-i18next";
import { Link, useNavigate } from "react-router";

import { createRecipe } from "../api/recipes";
import Card from "../components/Card";
import PageHeader from "../components/PageHeader";
import RecipeForm from "../recipes/RecipeForm";

export default function NewRecipePage() {
  const { t } = useTranslation();
  const navigate = useNavigate();

  return (
    <>
      <PageHeader title={t("recipes.new")} />
      <Card>
        <RecipeForm
          title={t("recipes.new")}
          save={createRecipe}
          onSaved={(recipe) => void navigate(`/recipes/${recipe.id}/`)}
          cancel={
            <Link to="/recipes/" className="underline">
              {t("recipes.cancel")}
            </Link>
          }
        />
      </Card>
    </>
  );
}
