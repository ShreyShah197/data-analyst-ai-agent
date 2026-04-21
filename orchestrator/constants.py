from typing import Literal

AP_GROUPS = Literal[
    'State', 'PC', 'Zone', 'District', 'Assembly', 
    'Gender', 'Age', 'Area', 'Religion', 'Social Category', 
    'Caste', 'Education', 'Occupation'
]
AP_PARTIES = Literal['tdp', 'ysrcp', 'jsp', 'bjp', 'inc', 'others']
AP_ALLIANCES = Literal['nda', 'ysrcp', 'india', 'others']
AP_CMS = Literal['CBN', 'JMR', 'PK', 'LN', 'Others']
AP_SENTIMENTS = Literal['very_good', 'good', 'average', 'bad', 'very_bad', 'above_average', 'below_average']
AP_SUBGROUP_CATALOG = """
EXACT SUBGROUP DICTIONARY MAPPED TO ITS GROUP:
- Age: 18 to 23, 24 to 35, 36 to 45, 46 to 60, Above 60
- Area: Rural, Urban
- Assembly: 1_Ichchapuram, 10_Palakonda, 100_Gurazala, 101_Macherla, 102_Yerragondapalem, 103_Darsi, 104_Parchur, 
            105_Addanki, 106_Chirala, 107_Santhanuthalapadu, 108_Ongole, 109_Kandukur, 11_Kurupam, 110_Kondapi, 
            111_Markapuram, 112_Giddalur, 113_Kanigiri, 114_Kavali, 115_Atmakur, 116_Kovur, 117_Nellore City, 
            118_Nellore Rural, 119_Sarvepalli, 12_Parvathipuram, 120_Gudur, 121_Sullurpeta, 122_Venkatagiri, 
            123_Udayagiri, 124_Badvel, 125_Rajampet, 126_Kadapa, 127_Kodur, 128_Rayachoti, 129_Pulivendla, 
            13_Salur, 130_Kamalapuram, 131_Jammalamadugu, 132_Proddatur, 133_Mydukur, 134_Allagadda, 135_Srisailam, 
            136_Nandikotkur, 137_Kurnool, 138_Panyam, 139_Nandyal, 14_Bobbili, 140_Banaganapalle, 141_Dhone, 
            142_Pattikonda, 143_Kodumur, 144_Yemmiganur, 145_Mantralayam, 146_Adoni, 147_Alur, 148_Rayadurg, 
            149_Uravakonda, 15_Cheepurupalle, 150_Guntakal, 151_Tadipatri, 152_Singanamala, 153_Anantapur Urban, 
            154_Kalyandurg, 155_Raptadu, 156_Madakasira, 157_Hindupur, 158_Penukonda, 159_Puttaparthi, 
            16_Gajapathinagaram, 160_Dharmavaram, 161_Kadiri, 162_Thamballapalle, 163_Pileru, 164_Madanapalle, 
            165_Punganur, 166_Chandragiri, 167_Tirupati, 168_Srikalahasti, 169_Satyavedu, 17_Nellimarla, 170_Nagari, 
            171_Gangadhara Nellore, 172_Chittoor, 173_Puthalapattu, 174_Palamaner, 175_Kuppam, 18_Vizianagaram,
            19_Srungavarapukota, 2_Palasa, 20_Bhimli, 21_Visakhapatnam East, 22_Visakhapatnam South, 
            23_Visakhapatnam North, 24_Visakhapatnam West, 25_Gajuwaka, 26_Chodavaram, 27_V.Madugula, 
            28_Araku Valley, 29_Paderu, 3_Tekkali, 30_Anakapalli, 31_Pendurthi, 32_Elamanchili, 33_Payakaraopeta, 
            34_Narsipatnam, 35_Tuni, 36_Prathipadu, 37_Pithapuram, 38_Kakinada Rural, 39_Peddapuram, 4_Pathapatnam, 
            40_Anaparthy, 41_Kakinada City, 42_Ramachandrapuram, 43_Mummidivaram, 44_Amalapuram, 45_Razole, 
            46_Gannavaram, 47_Kothapeta, 48_Mandapeta, 49_Rajanagaram, 5_Srikakulam, 50_Rajahmundry City, 
            51_Rajamundry Rural, 52_Jaggampeta, 53_Rampachodavaram, 54_Kovvur, 55_Nidadavole, 56_Achanta, 
            57_Palacole, 58_Narasapuram, 59_Bhimavaram, 6_Amadalavalasa, 60_Undi, 61_Tanuku, 62_Tadepalligudem, 
            63_Unguturu, 64_Denduluru, 65_Eluru, 66_Gopalapuram, 67_Polavaram, 68_Chintalapudi, 69_Tiruvuru, 
            7_Etcherla, 70_Nuzvid, 71_Gannavaram, 72_Gudivada, 73_Kaikalur, 74_Pedana, 75_Machilipatnam, 
            76_Avanigadda, 77_Pamarru, 78_Penamaluru, 79_Vijaywada West, 8_Narasannapeta, 80_Vijayawada Central, 
            81_Vijayawada East, 82_Mylavaram, 83_Nandigama, 84_Jaggayyapeta, 85_Pedakurapadu, 86_Tadikonda (Sc), 
            87_Mangalagiri, 88_Ponnur, 89_Vemuru (Sc), 9_Rajam, 90_Repalle, 91_Tenali, 92_Bapatla, 93_Prathipadu (Sc),
            94_Guntur West, 95_Guntur East, 96_Chilakaluripet, 97_Narasaraopet, 98_Sattenapalli, 99_Vinukonda
- Caste: Agnikula Kshatriya, Arya Vysya, Boya, Brahmin, Goud, K Velama, Kalingas, Kamma, Kapu, Koya, Kummari, 
         Kuruba, Lambadas, Madiga, Mala, Mudiraj, Nayi Brahmin, Padmasali, Rajaka, Raju Kshatriya, Reddy, 
         Setti balija, Telaga, Turupu Kapu, Vaddera, Vishwakarma, Yadava, Yanadi, Yerukula      
- District: Alluri Sitharama Raju, Anakapalli, Ananthapuramu, Annamayya, Bapatla, Chittoor, Dr.B.R.Ambedkar Konaseema, 
            East Godavari, Eluru, Guntur, Kakinada, Krishna, Kurnool, Nandyal, NTR, Palnadu, Parvathipuram Manyam,
            Prakasam, Sri Potti Sriramulu Nellore, Sri Sathya Sai, Srikakulam, Tirupati, Visakhapatnam, Vizianagaram, 
            West Godavari, YSR
- Education: 11th to 12th Class, 8th to 10th Class, Below 8th Class, Diploma, No Education, Post Graduate, 
            Undergraduate
- Gender: Female, Male
- Occupation: Contractor, Driver, Farmer, Fishermen, Government Job, Housewife, Labour, Private Job, Self Business, 
              Student, Teacher, Unemployed   
- PC: 1_Aruku, 10_Eluru, 11_Machilipatnam, 12_Vijayawada, 13_Guntur, 14_Narasaraopet, 15_Bapatla, 16_Ongole, 
      17_Nandyal, 18_Kurnool, 19_Anantapur, 2_Srikakulam, 20_Hindupur, 21_Kadapa, 22_Nellore, 23_Tirupati, 24_Rajampet, 
      25_Chittoor, 3_Vizianagaram, 4_Visakhapatnam, 5_Anakapalli, 6_Kakinada, 7_Amalapuram, 8_Rajahmundry, 9_Narsapuram
- Religion: Christian, Hindu, Muslim
- Social Category: BC, OC, SC, ST
- State: State VS
- Zone: Zone 1, Zone 2, Zone 3, Zone 4, Zone 5
"""