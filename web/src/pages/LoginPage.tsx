import { useTranslation } from "react-i18next";
import { Link } from "react-router";

import { logIn, type Me } from "../api/auth";
import { errorDetail, GENERIC_ERROR } from "../api/errors";
import AuthForm from "../auth/AuthForm";
import { useAuth } from "../auth/context";
import PasswordField from "../components/PasswordField";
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
    if (status === 401 || status === 422) return errorDetail(data);
    return GENERIC_ERROR;
  }

  return (
    <AuthForm
      title={t("auth.logIn")}
      submitLabel={t("auth.logIn")}
      onSubmit={submit}
      footer={
        <Link to="/accounts/signup/" className="underline">
          {t("auth.signUp")}
        </Link>
      }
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
        autoComplete="current-password"
        required
      />
    </AuthForm>
  );
}
