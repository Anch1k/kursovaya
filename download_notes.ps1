$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$files = @'
data7/raw/note_2000/10_non_aug.jpeg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/2000/10_non_aug.jpeg 96aafa46ab04f31a8f5d22625666d0349b7c934962d2434a9feef87659dc7211
data7/raw/note_2000/10_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/2000/10_non_aug.jpg 243ebebf7bf386fb7e9a2a2c6d2d66be6950374eb9aac027c7b49c794f60b609
data7/raw/note_2000/1_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/2000/1_non_aug.jpg f4f4fe2635360259014b204a1044be864f323470d2e8fd16b010d195acf32608
data7/raw/note_2000/2_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/2000/2_non_aug.jpg fe5e4b7003edf7254ca77ffc99d8936ecb8f55008911777ca3eb14918069c0a8
data7/raw/note_2000/3_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/2000/3_non_aug.jpg 6c76a7f2fff7ee7cf2c1518f3a171bae6e826df7f99e0d24297b03584b9b6cef
data7/raw/note_2000/4_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/2000/4_non_aug.jpg 8bb45f5eba2b202c3504eae79291d4818365652e10a3f3fd7451e44023643d06
data7/raw/note_2000/5_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/2000/5_non_aug.jpg 66853568077261330158fcf46135a2cd8e95cdcdbf53a417bd6ae7884ca512fa
data7/raw/note_2000/6_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/2000/6_non_aug.jpg 6b58f87645c49777da308886e0324cc94e9c3a830673f88f4469e45b2d3c1483
data7/raw/note_2000/7_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/2000/7_non_aug.jpg f2a80f081e909ce538a09e9664e3b23c5dc8c3a9a9561fcd6890740740338065
data7/raw/note_2000/8_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/2000/8_non_aug.jpg 45e204dd7c958ee1156e4bb90c5e51ecf3f1e11d502c7e9f428c6569c503c36d
data7/raw/note_2000/9_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/2000/9_non_aug.jpg 7342ee8906fa31191aed3b715e8e3a3d6162e01426393e9d52cc05959ac2b07f
data7/raw/note_5000/10_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/5000/10_non_aug.jpg ae417cf445ef07920623411f546590853661e851057c8517f82496477a810f3e
data7/raw/note_5000/1_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/5000/1_non_aug.jpg 31d0674c2b2e4b4b945d9f2adfa569a1ee8eceb2a1bea7603c35995d218704de
data7/raw/note_5000/2_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/5000/2_non_aug.jpg 34378cabf5923df592d0aad6492bc811fca9fa6a00653919a84a9f44a695c614
data7/raw/note_5000/3_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/5000/3_non_aug.jpg 0b1855d1b1e3d03ec3cbd4fc330bf6283c49b76ca86aa7f58c554a3a09077e42
data7/raw/note_5000/4_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/5000/4_non_aug.jpg d657c8aa8ac061f89c3e1cd95be5329589907be151dcfc52d62240e988f52029
data7/raw/note_5000/5_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/5000/5_non_aug.jpg 6848192e5c8024423abcb7b8ac7e4e2b3f9245543c668789eaf6f10d20f71c39
data7/raw/note_5000/6_non_aug.jpeg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/5000/6_non_aug.jpeg 21f98eab017ae66fdb13c9d32bd09ef1b6596f9d2674dbad346abbdb936e9c26
data7/raw/note_5000/6_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/5000/6_non_aug.jpg e19f8b70f82048025a69e140bd60e1270f9013701ceeb9b12a636d635d66c1bf
data7/raw/note_5000/7_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/5000/7_non_aug.jpg 0c712f75f440679037651365932c7de509796c31bfbf57282405f3032ff98a3e
data7/raw/note_5000/8_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/5000/8_non_aug.jpg 632ad065030a7d93bb1ab1b4c73689831d10670062693866d5c737c0cca46dc5
data7/raw/note_5000/9_non_aug.jpg https://raw.githubusercontent.com/framaz/money_recognition/65f029123ef729909950e2143452ede5a07c658d/non_augmented_data/rubles/5000/9_non_aug.jpg 603775ada7725df279b2019db854d585d4bdce40c8d21a29b9a9cdc08cf932f2
data7/raw/note_2000/2000r_17_av.jpg https://raw.githubusercontent.com/anastasiareent-sudo/banknotes/3b0d3cfc7964189178d6df1380ecd39ae676bfbd/images/2000r_17_av.jpg d6a185d540a702277b9e5bfbb5afd459a7d9299b8651ed3845ed4428b3977cf2
data7/raw/note_2000/2000r_17_rv.jpg https://raw.githubusercontent.com/anastasiareent-sudo/banknotes/3b0d3cfc7964189178d6df1380ecd39ae676bfbd/images/2000r_17_rv.jpg d05b131cfd9dd5d711f45ecf68a6a83333ccfc81dbc63c94815d8e47a9a03e4f
data7/raw/note_5000/5000r_23_av.jpg https://raw.githubusercontent.com/anastasiareent-sudo/banknotes/3b0d3cfc7964189178d6df1380ecd39ae676bfbd/images/5000r_23_av.jpg 73fd2e01013a6ca38f57dc538cb7b909d3b758ff7dc63d462ba040600f559f8a
data7/raw/note_5000/5000r_23_rv.jpg https://raw.githubusercontent.com/anastasiareent-sudo/banknotes/3b0d3cfc7964189178d6df1380ecd39ae676bfbd/images/5000r_23_rv.jpg 1515856ead7dacdce88ce44b3f754e3fb891e2384650161829ec0296bc56921a
'@
foreach ($line in ($files -split '\r?\n')) {
    $relative, $url, $hash = $line -split ' '
    $target = Join-Path $PSScriptRoot $relative
    if ((Test-Path $target) -and ((Get-FileHash $target).Hash -eq $hash)) { continue }
    New-Item -ItemType Directory -Force (Split-Path $target) | Out-Null
    $pending = "$target.download"
    Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $pending
    if ((Get-FileHash $pending).Hash -ne $hash) { throw "Checksum mismatch for $relative" }
    Move-Item -Force $pending $target
    Write-Host "Saved $relative"
}
Write-Host 'Done. Run train_7.bat from the project folder.'
