// Giriş ekranı: seçilen rolü saklar ve o rolün sayfasını açar.

sessionStorage.removeItem(ROL_ANAHTARI);

const ogrenciId = new URLSearchParams(location.search).get("ogrenci");
for (const kart of document.querySelectorAll("a[data-secilen-rol]")) {
  // Rol değişince öğrenci ve danışman ekranında aynı öğrenci açık kalır.
  if (ogrenciId && kart.dataset.secilenRol !== "yonetici") {
    kart.search = `?${new URLSearchParams({ ogrenci: ogrenciId })}`;
  }
  kart.addEventListener("click", () => sessionStorage.setItem(ROL_ANAHTARI, kart.dataset.secilenRol));
}
