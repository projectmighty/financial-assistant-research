# İlk sohbet denemesinden kayıt karşılaştırmaya

[← Ana sayfa](README.md) · [Deney sonuçları](docs/tr-ozet.md) · [English](README.en.md)

Bir çalışan kasadaki farkı anlatırken önce tutarı söylüyor, sonra tarihi düzeltiyor. Birkaç mesaj sonra da bankaya yatırdığı paradan söz ediyor. Asistan son mesajı tek başına okursa ilk tutarı kaçırabilir. Bütün konuşmayı önüne koyarsak bu kez eski tarihle düzeltilmiş tarihi karıştırabilir.

Türkçe bir finans asistanı geliştirirken uğraştığımız sorunlardan biri buydu. Önce konuşmadan hesap için gereken bilgileri çıkarmaya çalıştık. Sonra hesabın dayandığı kayıtlara ne kadar güvenebileceğimizi sınadık.

## Sohbetten hesaba nasıl geçtik?

İlk sürüm mesajları alıp yanıtlıyordu. Ardından asistanın belgelerde arama yapmasını sağladık. Bir arama yöntemi sorudaki kelimeleri, diğeri anlamca yakın bölümleri buluyordu. Sonuçları bir araya getirip yeniden sıraladık.

Bir sonraki aşamada modelin hangi durumda arama yapacağına, geçmiş konuşmadan hangi bilgiyi kullanacağına ve ne zaman bir hesap aracına başvuracağına odaklandık. Bir kuralı anlatan belgeyle o kurala göre hazırlanmış örnek hesabı ayırdık. Örnekteki tutar, kullanıcının işlemine ait olmayabilirdi.

Modelin hangi kayıtları görebileceğini yazdığımız program belirliyordu. Model bir araç seçince program o aracı çalıştırıyor, ardından yanıtı kullanıcıya iletmeden önce kontrol ediyordu. Teknik belgelerde bu programa **harness** diyoruz.

## Bir soruyu yanıtlamak için neyi bilmek gerekiyor?

Bir çalışanın hangi kayıtları görebileceğini ve hangi işlemler için onay gerektiğini ayrı ayrı ele aldık. Aynı isteğin sohbet ekranından hesap aracına geçerken anlamını koruması gerekiyordu. Bu yüzden tarihin, tutarın ve kullanılan kaynağın işlem boyunca izini sürmeye başladık.

Örneğin bir kart ödemesinin hangi mağazaya ait olduğunu bulmak için ödeme kaydını okumak yetmiyordu. Terminalin hangi mağazaya bağlı olduğunu da bilmek gerekiyordu. Araç bu bilgiyi getirmeyince model eksik kayıtla karar vermek zorunda kalıyordu.

Farklı uygulamalardaki ortak işleri bir araya topladık. Ardından modelin işlem adımlarını kendisinin yazmasıyla, programın hazırladığı seçenekler arasından seçim yapmasını karşılaştırdık.

## Doğru aracı seçmek yeterli mi?

Günlük dille yazılmış 45 örnekte doğru yönlendirme sayısı bir denemeden diğerine 6’dan 25’e çıktı. Asistan eksik bilgiyi sormakta ve gerektiğinde isteği geri çevirmekte daha başarılı görünüyordu. Hesap ya da onay gerektiren 18 işe baktığımızda ise iki yöntemin de tek bir işi bile tamamlayamadığını gördük.

Bir başka denemede istekler önceden düzenlenmişti. Model işlem sırasını kendi yazdığında 36 denemenin 22’si başarılı oldu. Model hedefi seçip adımları program sıraladığında bu sayı 35’e çıktı. İlk yöntemde yedi deneme kesintiye uğradı. İki yöntemin de tamamladığı 29 örnekte sonuçlar 22 ve 28’di.

Bu iki çalışmayı yan yana koyunca, hazır alanlardan bir işlem seçmekle dağınık bir anlatımdan kullanıcının ne istediğini çıkarmanın ne kadar farklı işler olduğunu gördük.

## Bir yanıt yanlışsa hatayı kim yaptı?

İlk bakışta aynı görünen başarısızlıkları tek tek incelediğimizde dört ayrı durumla karşılaştık.

- **Model** bir komisyon sınırını o satışta uygulanan oran sandı.
- **Bizim programımız** bazı geçerli hesap önerilerini çalıştırmadan durdurdu. Bir öneri doğru olsa bile sonucun dayanağını ayrıca doğrulamak gerekiyordu.
- **Araç** bir ödemeyi mağazayla eşleştirmek için gereken bağlantıyı getirmedi.
- **Puanlama kuralımız** bir günün kapanış bakiyesini ertesi günün açılışında tekrar görünce aynı paranın iki kez sayıldığını sandı.

Son örnekte hatayı ararken kendi cevap anahtarımıza da dönmemiz gerekti. Sonradan fark ettiğimiz sorunları ayrıca kaydettik. İlk puanları koruduk.

## Yeni bir kural daha yazmak ne zaman işe yaramadı?

Banka, kasa ve diğer kayıtları karşılaştırdığımız bir çalışmada dil modeli kullanmadık. Her yeni hata karşısında kurallara bir istisna daha ekledik. Bir turda 27 vakanın 24’ünü çözdük. Ardından yaptığımız ek kontrollerde aynı tutarın iki kez sayılabildiği iki durum bulduk.

Bir sonraki turda 27 yeni vakanın 15’ini çözebildik. Bu kez üç kritik hata kaydettik. Hem vakalar hem yazılım değiştiği için aradaki farkın ne kadarını kurallara bağlayabileceğimizi bilmiyoruz. Bu yaklaşımı genişletmeyi o noktada bıraktık.

## Sonra ne denedik?

Hesap yapmayı araçlara bıraktık. Asistandan bir açıklama önermeden önce onu çürütebilecek kaydı aramasını istedik. Sonraki küçük denemelerde, doğrulanmış tutarı gösterip farkın nedeni konusunda belirsizliği açıkça yazan yanıtları da değerlendirdik.

Ayrı bir denemede asistan belgede ilgili bölümü buldu. Araçların canlı hesaplara erişimi olmadığı için güncel bakiyeyi veremeyeceğini söyledi. O örnekte doğru yerde durdu. Aynı davranışı farklı sorularda ne sıklıkla göstereceğini henüz bilmiyoruz.

[Deney sonuçlarını ve karşılaştırmaları Türkçe okuyun →](docs/tr-ozet.md)
