import { useTranslation } from "react-i18next";
import { useParams } from "react-router";

import { updateFood } from "../api/foods";
import Card from "../components/Card";
import FoodForm from "../foods/FoodForm";
import { useFood } from "../foods/useFood";

export default function EditFoodPage() {
  const { t } = useTranslation();
  const id = Number(useParams().id);
  const { food, error } = useFood(id);

  if (error)
    return (
      <Card>
        <p role="alert" className="text-red-700">
          {error}
        </p>
      </Card>
    );
  if (!food) return null;

  return (
    <FoodForm
      title={t("foods.editTitle", { name: food.name })}
      food={food}
      save={(label) => updateFood(id, label)}
    />
  );
}
