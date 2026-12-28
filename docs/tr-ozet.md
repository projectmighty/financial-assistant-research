# Deney sonuçlarını nasıl okumalı?

[← Ana sayfa](../README.md) · [Deneylerin hikâyesi](../README.tr.md) · [English](../README.en.md)

Bir görevde başarı, bazen doğru hesabı göstermek, bazen de eksik belgeyi istemek anlamına geliyor. Örneğin banka ekstresinin eksik olduğu bir soruda asistanın tutar söylemekten kaçınması doğru davranış olabilir. Bu nedenle aşağıdaki başarı sayılarını, doğru yapılmış hesap sayısı olarak okumamak gerekir.

**İlk deneme** modelin o sırada ürettiği yanıta verilen puandır. **Yeniden değerlendirmede** ise modele soruyu tekrar sormadan, kaydettiğimiz yanıtı yeni kurallarla işliyoruz. Bu iki sonucu ayrı gösteriyoruz.

## Aynı sorulara yedi farklı yaklaşım

22 sorunun dokuzu hesap, dokuzu kullanıcıya onay için bir işlem taslağı gösterme, ikisi eksik bilgi isteme, ikisi de isteği reddetme gerektiriyordu. Her yöntemi üç model ayarıyla denedik. Böylece yöntem başına 66 sonuç kaydettik. Toplam 462 gözlemimiz var ama hepsi aynı 22 sorudan geliyor.

| İlk denemede hangi yöntemi kullandık? | Başarılı görev / 66 | Başarılı hesap / 27 | Gereksiz duruş |
|---|---:|---:|---:|
| Önceki sistemi olduğu gibi kullandık | 13 | 0 | 44 |
| Modelden tek bir işlem önermesini istedik | 26 | 13 | 33 |
| Seçenekleri program hazırladı, model seçti | 46 | 14 | 12 |
| Kullanılan değerleri kaynak metindeki yerleriyle eşleştirdik | 22 | 11 | 42 |
| İşlemi adımlara ayırıp ikinci kez okuttuk | 26 | 7 | 38 |
| Ara kontrolleri azalttık | 34 | 4 | 13 |
| İlk yanıttan önce belge ekledik | 22 | 11 | 43 |

Programın seçenekleri hazırladığı yöntemde altı bağlantı hatası vardı. Eksik çağrılar tamamlandığında başarı sayısı 46’dan 49’a çıktı. Tabloda ilk sonucu bıraktık.

Tek işlem önerilen yöntemde, aynı taslaklardaki değerleri hesap aracına aktarma biçimini değiştirince 26 yerine 64 başarı gördük. Ayrı bir gruptaki 36 yeni soruda aynı karşılaştırmanın sonucu 19 ve 30 oldu. İlk gruptaki 64 başarıyı yeni sorulara genelleyemeyiz.

[Ayrıntılı yöntem tablosu](../data/architecture_matrix_462.csv) · [Ek 36 soru](../data/extension_outcomes.csv)

## Hangi kontroller yararlı oldu?

Sayıların yazım biçimini düzenledikten sonra 66 denemede 41 başarı, iki tutar veya dayanak hatası vardı. Bu kayıtları farklı kurallarla yeniden değerlendirdik.

| Uygulanan kontrol | Ne gördük? |
|---|---|
| Yanıttaki sayıları denetleme | İki riski yakaladı. Önceki 41 başarının 26’sını da engelledi. Geriye 15 başarı kaldı. |
| İsteği, veri biçimini ve kaynağı birlikte denetleme | Ayrı bir denemede 18 başarı elde ettik. |
| Hesapta kullanılacak değerleri kaynakla eşleştirme | Başarı sayısı 41’de kaldı. İki hata da engellendi. Gereksiz duruşlar 13’ten 19’a çıktı. |

Son yöntemi 36 ek görevde de denedik. Başarı sayısı 24’te kaldı. Kayıtlardaki beş tutar veya dayanak hatasını engelledik ama gereksiz duruş sayısı 7’den 12’ye çıktı. Bu örneklerde başka hata görmemiş olmamız, yeni işlemlerde hiç hata çıkmayacağı anlamına gelmiyor.

[Kontrollerin ayrı ayrı sonuçları](../data/verifier_ablation_switches.csv)

## Belge arama ne zaman işe yaradı?

Aşağıdaki her satırda aynı sorulara belge arama kapalıyken ve açıkken verilen yanıtları karşılaştırıyoruz. Son sütun, modelin görev başına işlediği ortalama metin parçası sayısındaki artışı gösteriyor. Bu parçalara teknik belgelerde “token” deniyor.

| Sorular ve yöntem | Kapalıyken başarı | Açıkken başarı | Metin artışı |
|---|---:|---:|---:|
| 22 soru, tek işlem önerisi | 10 | 10 | %75,6 |
| 22 soru, hazır seçenekler | 17 | 17 | %129,5 |
| 22 soru, işlem kılavuzu | 13 | 20 | %67,6 |
| 22 soru, aynı yanıtları kaynak kontrolünden geçirince | 13 | 20 | %67,6 |
| 22 soru, farklı araç açıklamaları | 19 | 18 | %50,3 |
| 12 yeni soru, tek işlem önerisi | 7 | 8 | %62,4 |
| 12 yeni soru, ilk belge ekleme yöntemi | 2 | 1 | %14,0 |
| 12 yeni soru, işlem kılavuzu | 7 | 10 | %81,5 |
| 12 yeni soru, aynı yanıtları kaynak kontrolünden geçirince | 7 | 10 | %81,5 |
| Son 16 soru | 9 | 13 | %29,3 |
| Aynı gruptan daha önce görülen soruyu çıkarınca | 9 | 13 | %28,3 |

Kılavuz kullanılan yöntemde gerektiğinde modele ikinci kez başvurduk. Bu nedenle iyileşmenin ne kadarını belgelere borçlu olduğumuzu bilmiyoruz. Kaynak kontrolü satırlarında aynı yanıtları ve onların metin miktarını kullandık. Bu satırlar ek model çağrısı içermiyor.

12 yeni soruda kılavuzlu yöntem bir mali hataya yol açtı. Kaynak kontrolü hatalı yanıtı durdurdu, ancak soru başarısız kaldı. 22 soruda araç açıklamalarını değiştirdiğimiz karşılaştırmada ise belge araması açıkken modele bir kez daha başvurduk.

Son 16 soruda model komisyon üst sınırını uygulanan oran sandı. Bu grupta beş yanıt düzeldi, bir yanıt bozuldu. Sonradan aynı kayıtları daha sıkı bir kaynak kontrolünden geçirdiğimizde komisyon hatasını durdurabildik ve 13 başarıyı koruduk. Tablonun son iki satırı aynı hatayı içeriyor. Bunları iki ayrı olay olarak saymıyoruz.

Belge arama kapalıyken yalnızca araçların nasıl anlatıldığını da değiştirdik. Bir karşılaştırmada 22 sorudaki başarı sayısı 4’ten 13’e, diğerinde 10’dan 19’a çıktı. Çok sayıda deneme arasından seçilen bu sonuçları yeni sorularda doğrulamak gerekiyor.

[Belge arama karşılaştırmaları](../data/rag_ablation_retrieval.csv) · [Hangi yanıtlar değişti?](../data/retrieval_final_16.csv)

## Aynı 24 soruyu farklı modellere sorunca

Bu grupta 11 hesap, dört onay önizlemesi ve dokuz açıklama ya da ret görevi vardı.

| Model ve ayar | Başarılı görev / 24 | Başarılı hesap / 11 |
|---|---:|---:|
| Qwen 3.6 | 12 | 2 |
| Qwen 4, FP8 | 14 | 3 |
| Qwen 4, BF16 | 14 | 3 |
| DeepSeek, standart | 14 | 3 |
| DeepSeek, düşük düşünme düzeyi | 12 | 2 |

Qwen 4’ün iki ayarı da standart DeepSeek ile aynı 14 soruda başarılı oldu. Üçünde de program sekiz geçerli hesap önerisinin beşini durdurdu. Kapsam kontrolünü değiştirip kayıtlı yanıtları yeniden değerlendirdiğimizde başarı sayısı 14’ten 17’ye çıktı. Sonraki denemelerde indirimleri ve koşullu fiyatları farklı ifadelerle sorunca sistem 13 hatalı öneriyi kabul etti.

DeepSeek’in düşük düşünme düzeyinde 23 çağrının dördü yanıt sınırına takıldı. Standart ayara göre işlenen toplam metin miktarı %71,6 arttı. Araçsız ayrı denemede 11 hesap yanıtının dördü beklenen sonuçla eşleşti. O denemede hesap aracının çalıştığını gösteren bir kayıt olmadığı için bu dört yanıtı yukarıdaki doğrulanmış hesaplara katmadık.

[24 sorunun sonuçları](../data/field24_outcomes.csv) · [Süre ve çağrı sayıları](../data/field24_models_deepseek.csv)

## Kayıt karşılaştırmada neden tek bir ortalama vermedik?

Dil modeli kullanmadan yürüttüğümüz altı turda, her seferinde 27 farklı vakayı inceledik. Sırasıyla 18, 13, 14, 22, 24 ve 15 başarı kaydettik. Hem kurallar hem vakalar değişti. Son turdaki üç kritik hataya ek olarak, cevap anahtarında da bir etiket hatası ve iki eksik gördük. İlk sonuçları değiştirmedik.

[Kayıt karşılaştırma sonuçları](../data/reconciliation_trajectory.csv)

## Neyi henüz bilmiyoruz?

Bir insanın yönettiği küçük denemelerde, hesapla birlikte açıklama sunan bir biçim dört görevin hiçbirinde başarılı olamadı. Biçimi değiştirince başka üç görevin üçünü de geçti. Farklı sorularla alınan bu küçük örnekler hangi biçimin daha iyi olduğuna karar vermek için yetersiz.

Bir sonraki araştırma sorumuz, asistanın eksik kanıtı kendi başına aramasına izin verdiğimizde ne olacağı. Bunun için planlanan 40 soruluk karşılaştırmayı yerel modellerle henüz yapmadık.

[Deneylerin hikâyesine dön](../README.tr.md) · [İngilizce araştırma bölümleri](../README.en.md#research-notes) · [Veri dosyalarını incele](../data/README.md)
