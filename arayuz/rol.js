// Rol seçimi: her sayfa <html data-rol="..."> ile kendi rolünü yazar.
// Rol seçilmemişse veya başka bir rol seçiliyse giriş ekranı açılır.
// Bu yalnızca ekranları ayırır, parola sormaz ve güvenlik sağlamaz.

const ROL_ANAHTARI = "dersrota-rol";

// Rol yalnızca açık sekmede tutulur, sekme kapanınca silinir.
const sayfaRolu = document.documentElement.dataset.rol;
if (sayfaRolu && sessionStorage.getItem(ROL_ANAHTARI) !== sayfaRolu) {
  document.documentElement.hidden = true;  // yönlenirken sayfa görünüp kaybolmasın
  location.replace(`giris.html${location.search}`);
}
