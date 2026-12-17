import { useTranslation } from "react-i18next";

import { updateMe, type Me } from "../api/auth";
import { useAuth } from "../auth/context";
import LanguageSwitch from "../components/LanguageSwitch";
import SettingsForm from "../components/SettingsForm";
import { useDraft } from "./useDraft";

export default function AccountForm({
  onDirtyChange,
}: {
  onDirtyChange: (dirty: boolean) => void;
}) {
  const { t } = useTranslation();
  const { me, setMe } = useAuth();
  const form = useDraft<Pick<Me, "language">>({
    initial: { language: me!.language },
    save: (_, draft) => updateMe({ language: draft.language }),
    // The answer is the whole user; a new language is applied from it.
    onSaved: (user) => setMe(user as Me),
    onDirtyChange,
  });

  return (
    <SettingsForm
      label={t("settings.account")}
      {...form}
      onSave={() => void form.save()}
      onDiscard={form.discard}
    >
      <LanguageSwitch
        value={form.draft!.language}
        onChange={(language) => form.change({ language })}
      />
    </SettingsForm>
  );
}
