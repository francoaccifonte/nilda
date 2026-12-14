import { useTranslation } from "react-i18next";
import { Link } from "react-router";

import { logIn, type Me } from "../api/auth";
import AuthForm from "../auth/AuthForm";
import { useAuth } from "../auth/context";
import TextField from "../components/TextField";

export default function LoginPage() {
  const { t } = useTranslation();
  const { setMe } = useAuth();

  async function submit(values: Record<string, string>) {
    const { status, data } = await logIn(values as Parameters<typeof logIn>[0]);
    if (status === 200) {
      setMe(data as Me);
      return null;
    }
    if (status === 401) return t("auth.errors.invalidCredentials");
    return t("auth.errors.generic");
  }

  return (
    <AuthForm
      title={t("auth.logIn")}
      submitLabel={t("auth.logIn")}
      onSubmit={submit}
      footer={<Link to="/accounts/signup/">{t("auth.signUp")}</Link>}
    >
      <TextField
        label={t("auth.email")}
        name="email"
        type="email"
        autoComplete="email"
        required
      />
      <TextField
        label={t("auth.password")}
        name="password"
        type="password"
        autoComplete="current-password"
        required
      />
    </AuthForm>
  );
}
