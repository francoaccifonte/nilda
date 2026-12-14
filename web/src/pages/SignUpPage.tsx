import { useTranslation } from "react-i18next";
import { Link } from "react-router";

import { signUp, type Me } from "../api/auth";
import { errorDetail, GENERIC_ERROR } from "../api/errors";
import AuthForm from "../auth/AuthForm";
import { useAuth } from "../auth/context";
import PasswordField from "../components/PasswordField";
import TextField from "../components/TextField";

export default function SignUpPage() {
  const { t } = useTranslation();
  const { setMe } = useAuth();

  async function submit(values: Record<string, string>) {
    const { status, data } = await signUp(
      values as Parameters<typeof signUp>[0],
    );
    if (status === 201) {
      setMe(data as Me);
      return null;
    }
    if (status === 409 || status === 422) return errorDetail(data);
    return GENERIC_ERROR;
  }

  return (
    <AuthForm
      title={t("auth.signUp")}
      submitLabel={t("auth.signUp")}
      onSubmit={submit}
      footer={<Link to="/accounts/login/">{t("auth.logIn")}</Link>}
    >
      <TextField
        label={t("auth.email")}
        name="email"
        type="email"
        autoComplete="email"
        required
      />
      <PasswordField
        label={t("auth.password")}
        name="password"
        autoComplete="new-password"
        required
      />
      <TextField
        label={t("auth.householdName")}
        name="household_name"
        maxLength={100}
        required
      />
    </AuthForm>
  );
}
