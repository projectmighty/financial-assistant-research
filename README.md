# Türkçe bir finans asistanı geliştirirken ne öğrendik?

[Deneylerin hikâyesi](README.tr.md) · [Sonuçlar ve tablolar](docs/tr-ozet.md) · [English](README.en.md)

Bir mağazada gün sonu sayımında kasada eksik para çıkıyor. Çalışan, o tutarı dün bankaya yatırdığını söylüyor. Asistanın elinde yalnızca bugünün banka ekstresi var.

**Kasada gerçekten açık var mı?**

İlk denemelerimizden birinde program bu soruya “evet” diye yanıt verdi. Tutarları karşılaştırmış, ekstrede yatırılan parayı bulamamıştı. Oysa baktığı ekstre, çalışanın sözünü ettiği günü kapsamıyordu.

Asistanın burada sorması gereken soru basitti.

> Dünün ekstresini de görebilir miyim?

## Neyi araştırdık?

Yerel bilgisayarlarda çalışan bir dil modelinin Türkçe soruları anlayıp finansal kayıtları incelemesini istedik. Hesapları ayrı bir araç yapacaktı. Modelin görevi hangi kayıtların gerektiğine karar vermek, uygun aracı seçmek ve sonucun neye dayandığını açıklamaktı.

Denemeleri yapay olarak hazırladığımız örnekler üzerinde yürüttük. Kimi soruda doğru tutarı bulmak önemliydi. Kiminde ise eksik bilgiyi sormak, yetki dışındaki bir isteği geri çevirmek ya da işlem yapmadan önce onay beklemek gerekiyordu.

**Donanım** · 8 × NVIDIA DGX Spark

## Doğru belge nasıl yanlış hesaba yol açtı?

Bir kart işleminin komisyonunu hesaplarken asistanın önüne ilgili belgeyi getirdik. Belge, alınabilecek **en yüksek komisyon oranını** veriyordu. Model bunu o satışta **uygulanan oran** olarak kabul etti. Hesap aracı kendisine verilen sayıları doğru çarptı. Yine de sonuç, o işlemde kesilen komisyonu göstermiyordu.

Komisyon sorusu, 16 soruluk bir denemenin parçasıydı. Belge aramayı açınca beş soruda sonuç düzeldi, birinde bozuldu. Doğru yanıt sayısı 9’dan 13’e çıktı. Yalnızca bu artışa baksaydık yanlış komisyon hesabını gözden kaçırabilirdik.

Başka bir denemede aynı 22 soruyu belge araması kapalıyken ve açıkken sorduk. Bu kez doğru yanıt sayısı 19’dan 18’e düştü.

## Daha fazla kontrol ekleyince ne oldu?

Yanıtta geçen sayıları tek tek denetleyen bir kural denedik. Kural, kayıtlardaki iki mali riski de yakaladı. Ancak daha önce başarılı sayılan 41 yanıtın 26’sını da engelledi.

Başka bir yöntemde, hesap için seçilen değerlerin hangi kayıttan geldiğine baktık. Bu kez 41 başarıyı koruduk. Yine de asistanın yanıt verebileceği hâlde durduğu örneklerin sayısı 13’ten 19’a çıktı. Kullanıcının yaşadığı farkı yalnızca başarı sayısına bakarak göremezdik.

## Modeli değiştirince ne oldu?

Aynı 24 soruyu iki farklı Qwen4 ayarıyla ve DeepSeek ile denedik. Üçü de aynı 14 soruda başarılı oldu. Ortak kurallarımızın, soruların ve puanlama biçimimizin bu benzerlikte ne kadar payı olduğunu ölçemedik.

**Asistan bu sonuca hangi kayıttan ulaştı? Hangi kayıt fikrini değiştirebilir?** Bugün aynı çalışmaya başlasak her yanıt için bu iki soruyu sorardık. Kasa örneğinde ikinci sorunun cevabı bir önceki günün ekstresiydi.

## Okumaya devam edin

- [İlk sohbet denemesinden kayıt karşılaştırmaya](README.tr.md) — Hangi yaklaşımı neden değiştirdik? Modelin, aracın ve bizim yaptığımız hataları nasıl ayırdık?
- [Deney sonuçları ve sınırları](docs/tr-ozet.md) — Hangi yöntemi neyle karşılaştırdık? Hangi sonuçlar aynı yanıtları yeniden değerlendirerek elde edildi?

Bu denemeler, asistanın gerçek finansal işlemlerde ne kadar güvenilir olduğunu göstermeye yetmiyor. [Sonuç dosyaları](data/README.md) ve [örnek kodlar](code/README.md) ayrı bölümlerde.

Kod [MIT](LICENSE-MIT), araştırma metinleri, şemalar ve tablolar [CC BY 4.0](LICENSE-CC-BY-4.0) kapsamında. [Lisans kapsamı](LICENSE.md) · [Üçüncü taraf lisansları](THIRD_PARTY_LICENSES.md)
