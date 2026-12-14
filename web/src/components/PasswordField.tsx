import { useState, type ComponentProps } from "react";
import { useTranslation } from "react-i18next";

import Button from "./Button";
import TextField from "./TextField";

type Props = Omit<ComponentProps<typeof TextField>, "type" | "action">;

export default function PasswordField(props: Props) {
  const { t } = useTranslation();
  const [revealed, setRevealed] = useState(false);
  const action = revealed ? "hide" : "show";

  return (
    <TextField
      {...props}
      type={revealed ? "text" : "password"}
      action={
        <Button
          variant="secondary"
          aria-label={t(`password.${action}Field`, { field: props.label })}
          onClick={() => setRevealed(!revealed)}
        >
          {t(`password.${action}`)}
        </Button>
      }
    />
  );
}
