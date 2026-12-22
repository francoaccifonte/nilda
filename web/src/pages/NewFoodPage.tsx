import { useTranslation } from "react-i18next";

import { createFood } from "../api/foods";
import FoodForm from "../foods/FoodForm";

export default function NewFoodPage() {
  const { t } = useTranslation();

  return <FoodForm title={t("foods.new")} save={createFood} />;
}
