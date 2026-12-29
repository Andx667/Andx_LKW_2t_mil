// Written by tools/build_addon.py
//! Material of every emblem, character and symbol on the plates and signs
class Andx_UnimogSignTable
{
	protected static ref map<string, ResourceName> s_mMaterials;

	//------------------------------------------------------------------------------------------------
	static ResourceName Get(string key)
	{
		if (!s_mMaterials)
			Fill();

		ResourceName material;
		s_mMaterials.Find(key, material);
		return material;
	}

	//------------------------------------------------------------------------------------------------
	protected static void Fill()
	{
		s_mMaterials = new map<string, ResourceName>();
		s_mMaterials.Insert("Echelon_Battalion", "{7AF781FDBD36BD5A}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Echelon_Battalion.emat");
		s_mMaterials.Insert("Echelon_Battalion_Dark", "{BB6CD23B65876457}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Echelon_Battalion_Dark.emat");
		s_mMaterials.Insert("Echelon_Company", "{1B6149C6C83D01F1}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Echelon_Company.emat");
		s_mMaterials.Insert("Echelon_Company_Dark", "{E0F6B36AA9771D94}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Echelon_Company_Dark.emat");
		s_mMaterials.Insert("Echelon_None", "{763CC55296BE658C}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Echelon_None.emat");
		s_mMaterials.Insert("Echelon_Platoon", "{B6C627C334466D27}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Echelon_Platoon.emat");
		s_mMaterials.Insert("Echelon_Platoon_Dark", "{AECBC864EA13C0A4}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Echelon_Platoon_Dark.emat");
		s_mMaterials.Insert("Echelon_Regiment", "{B722ECD67468B53F}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Echelon_Regiment.emat");
		s_mMaterials.Insert("Echelon_Regiment_Dark", "{AD1D49BBD0646764}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Echelon_Regiment_Dark.emat");
		s_mMaterials.Insert("Echelon_Section", "{292938054D39E987}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Echelon_Section.emat");
		s_mMaterials.Insert("Echelon_Section_Dark", "{10FB3B2FAA81517C}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Echelon_Section_Dark.emat");
		s_mMaterials.Insert("Echelon_Squad", "{ED2C378C00A7A64E}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Echelon_Squad.emat");
		s_mMaterials.Insert("Echelon_Squad_Dark", "{39B2011235313FD3}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Echelon_Squad_Dark.emat");
		s_mMaterials.Insert("Sign_0", "{7403495569A0D7EF}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_0.emat");
		s_mMaterials.Insert("Sign_0_Dark", "{9ED0C8A0E8805D6E}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_0_Dark.emat");
		s_mMaterials.Insert("Sign_1", "{F9DA0A799B626D4A}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_1.emat");
		s_mMaterials.Insert("Sign_1_Dark", "{74F26A74D5953C47}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_1_Dark.emat");
		s_mMaterials.Insert("Sign_2", "{14BC0CA088ABFDC2}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_2.emat");
		s_mMaterials.Insert("Sign_2_Dark", "{69E5555962BD2E70}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_2_Dark.emat");
		s_mMaterials.Insert("Sign_3", "{6388C1FCA1854088}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_3.emat");
		s_mMaterials.Insert("Sign_3_Dark", "{D347FF235E764422}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_3_Dark.emat");
		s_mMaterials.Insert("Sign_4", "{2CEB753E069FC930}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_4.emat");
		s_mMaterials.Insert("Sign_4_Dark", "{E3D57549BEEDCF3C}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_4_Dark.emat");
		s_mMaterials.Insert("Sign_5", "{66C6B25FAA879025}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_5.emat");
		s_mMaterials.Insert("Sign_5_Dark", "{725A0A5A2C3230BC}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_5_Dark.emat");
		s_mMaterials.Insert("Sign_6", "{B1BA2FA3A4B0E5F8}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_6.emat");
		s_mMaterials.Insert("Sign_6_Dark", "{1DDC2B42FA71D885}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_6_Dark.emat");
		s_mMaterials.Insert("Sign_7", "{5515479FFFDA5948}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_7.emat");
		s_mMaterials.Insert("Sign_7_Dark", "{70447C6A4B9C403D}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_7_Dark.emat");
		s_mMaterials.Insert("Sign_8", "{E55AE7615BB057F7}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_8.emat");
		s_mMaterials.Insert("Sign_8_Dark", "{C0F2B35BF5BEA132}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_8_Dark.emat");
		s_mMaterials.Insert("Sign_9", "{7036E7F077D0A173}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_9.emat");
		s_mMaterials.Insert("Sign_9_Dark", "{704B2C7521AFF272}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_9_Dark.emat");
		s_mMaterials.Insert("Sign_A", "{7EBD4843DDB1F76A}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_A.emat");
		s_mMaterials.Insert("Sign_A_Dark", "{A9B302B8584EEAA3}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_A_Dark.emat");
		s_mMaterials.Insert("Sign_B", "{B6E5431DE8F26770}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_B.emat");
		s_mMaterials.Insert("Sign_B_Dark", "{231DFA869FAA6DB0}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_B_Dark.emat");
		s_mMaterials.Insert("Sign_Blank", "{DF50C4D049A6E52B}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_Blank.emat");
		s_mMaterials.Insert("Sign_C", "{3D573A7D3DB49BCF}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_C.emat");
		s_mMaterials.Insert("Sign_C_Dark", "{D5B7950DF519BB6D}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_C_Dark.emat");
		s_mMaterials.Insert("Sign_D", "{5D9B6BC95538A7EC}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_D.emat");
		s_mMaterials.Insert("Sign_D_Dark", "{E442AADEF85DACF9}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_D_Dark.emat");
		s_mMaterials.Insert("Sign_E", "{1E9506D482604509}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_E.emat");
		s_mMaterials.Insert("Sign_E_Dark", "{0AE1D77C8ED4DE41}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_E_Dark.emat");
		s_mMaterials.Insert("Sign_F", "{5A04D32D1A2C77CF}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_F.emat");
		s_mMaterials.Insert("Sign_F_Dark", "{06CC15337C86CF0C}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_F_Dark.emat");
		s_mMaterials.Insert("Sign_G", "{1EC5B791356ED259}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_G.emat");
		s_mMaterials.Insert("Sign_G_Dark", "{B4090B5412B6375A}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_G_Dark.emat");
		s_mMaterials.Insert("Sign_H", "{ADCAB6014C175100}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_H.emat");
		s_mMaterials.Insert("Sign_H_Dark", "{EEE8118C25214773}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_H_Dark.emat");
		s_mMaterials.Insert("Sign_I", "{CE79CFEA77DDDA8B}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_I.emat");
		s_mMaterials.Insert("Sign_I_Dark", "{509D9233BE823BB0}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_I_Dark.emat");
		s_mMaterials.Insert("Sign_J", "{97A52B0560FBC64B}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_J.emat");
		s_mMaterials.Insert("Sign_J_Dark", "{D6BB8363C78D0468}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_J_Dark.emat");
		s_mMaterials.Insert("Sign_K", "{F4CC48F5DC82B9D6}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_K.emat");
		s_mMaterials.Insert("Sign_K_Dark", "{5E2DB28245B3DE90}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_K_Dark.emat");
		s_mMaterials.Insert("Sign_L", "{A362D9E24DEA937E}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_L.emat");
		s_mMaterials.Insert("Sign_L_Dark", "{B0C7CB368F3CAD68}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_L_Dark.emat");
		s_mMaterials.Insert("Sign_M", "{A204EE1D2958220B}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_M.emat");
		s_mMaterials.Insert("Sign_M_Dark", "{26EC4996A518F3DA}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_M_Dark.emat");
		s_mMaterials.Insert("Sign_N", "{FD9B82F8A16DF60D}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_N.emat");
		s_mMaterials.Insert("Sign_N_Dark", "{A7BC8767AE4F0775}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_N_Dark.emat");
		s_mMaterials.Insert("Sign_O", "{FE1AA4E1423923B3}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_O.emat");
		s_mMaterials.Insert("Sign_O_Dark", "{58EE441FC5F1EFEC}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_O_Dark.emat");
		s_mMaterials.Insert("Sign_P", "{E0649C369F5BD810}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_P.emat");
		s_mMaterials.Insert("Sign_P_Dark", "{A39436B37681EDFE}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_P_Dark.emat");
		s_mMaterials.Insert("Sign_Q", "{4B54777D3C170A23}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_Q.emat");
		s_mMaterials.Insert("Sign_Q_Dark", "{62DB7056DD2FD05C}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_Q_Dark.emat");
		s_mMaterials.Insert("Sign_R", "{4D2EF23DE80F2B23}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_R.emat");
		s_mMaterials.Insert("Sign_R_Dark", "{1DAC204D68217406}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_R_Dark.emat");
		s_mMaterials.Insert("Sign_S", "{D5FD93CFDC7355CF}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_S.emat");
		s_mMaterials.Insert("Sign_S_Dark", "{076FDFE9477B3B24}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_S_Dark.emat");
		s_mMaterials.Insert("Sign_T", "{B0C678AEB9E6AC75}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_T.emat");
		s_mMaterials.Insert("Sign_T_Dark", "{5FDE86BD415A7614}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_T_Dark.emat");
		s_mMaterials.Insert("Sign_U", "{0FCE1CA5533F1A13}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_U.emat");
		s_mMaterials.Insert("Sign_U_Dark", "{795D7CFF816762C3}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_U_Dark.emat");
		s_mMaterials.Insert("Sign_V", "{36C5D0CBB4F73ABE}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_V.emat");
		s_mMaterials.Insert("Sign_V_Dark", "{FC03E2ED9A1DC3A0}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_V_Dark.emat");
		s_mMaterials.Insert("Sign_W", "{3B84CC0FCA078ABE}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_W.emat");
		s_mMaterials.Insert("Sign_W_Dark", "{FA581CBAA8BCB3D6}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_W_Dark.emat");
		s_mMaterials.Insert("Sign_X", "{39222A68A5334383}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_X.emat");
		s_mMaterials.Insert("Sign_X_Dark", "{AA6F77B1276EA0FB}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_X_Dark.emat");
		s_mMaterials.Insert("Sign_Y", "{B97A9811F7A0D36B}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_Y.emat");
		s_mMaterials.Insert("Sign_Y_Dark", "{CEDFD35D254D5667}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_Y_Dark.emat");
		s_mMaterials.Insert("Sign_Z", "{C3B0BE04F18D7FB3}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_Z.emat");
		s_mMaterials.Insert("Sign_Z_Dark", "{2A72C4FDF87B7F62}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_Z_Dark.emat");
		s_mMaterials.Insert("Symbol_Armour", "{EF5C07F991276250}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Armour.emat");
		s_mMaterials.Insert("Symbol_Armour_Dark", "{382534C10C955184}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Armour_Dark.emat");
		s_mMaterials.Insert("Symbol_Artillery", "{DCD51FC21FEAEDCE}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Artillery.emat");
		s_mMaterials.Insert("Symbol_Artillery_Dark", "{6091EAB5CC685425}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Artillery_Dark.emat");
		s_mMaterials.Insert("Symbol_Engineers", "{8A946BBD766A9C94}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Engineers.emat");
		s_mMaterials.Insert("Symbol_Engineers_Dark", "{36A9888752B7753F}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Engineers_Dark.emat");
		s_mMaterials.Insert("Symbol_FDGOUltras", "{BA40474CCEA6217A}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_FDGOUltras.emat");
		s_mMaterials.Insert("Symbol_FDGOUltras_Dark", "{DC35CFC42D2AC3E0}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_FDGOUltras_Dark.emat");
		s_mMaterials.Insert("Symbol_Frame", "{283818F5FFAB7449}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Frame.emat");
		s_mMaterials.Insert("Symbol_Frame_Dark", "{889547F75398DF62}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Frame_Dark.emat");
		s_mMaterials.Insert("Symbol_Headquarters", "{9B4538417760A5F3}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Headquarters.emat");
		s_mMaterials.Insert("Symbol_Headquarters_Dark", "{3B2CF8346025ED55}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Headquarters_Dark.emat");
		s_mMaterials.Insert("Symbol_Infantry", "{0E389B9733A910F0}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Infantry.emat");
		s_mMaterials.Insert("Symbol_Infantry_Dark", "{70A40C6FB57EA8B8}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Infantry_Dark.emat");
		s_mMaterials.Insert("Symbol_Maintenance", "{817ABA8E9DC40FE7}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Maintenance.emat");
		s_mMaterials.Insert("Symbol_Maintenance_Dark", "{F3D4753FC1471CB8}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Maintenance_Dark.emat");
		s_mMaterials.Insert("Symbol_MechInfantry", "{C85A06F1E602E038}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_MechInfantry.emat");
		s_mMaterials.Insert("Symbol_MechInfantry_Dark", "{B60A5EEC6CD14C11}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_MechInfantry_Dark.emat");
		s_mMaterials.Insert("Symbol_Medical", "{0EF7DB87F0EEBCBC}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Medical.emat");
		s_mMaterials.Insert("Symbol_Medical_Dark", "{BD1B1CC749B30D32}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Medical_Dark.emat");
		s_mMaterials.Insert("Symbol_MedicalCentre", "{44DCCD2AD90F74DB}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_MedicalCentre.emat");
		s_mMaterials.Insert("Symbol_MedicalCentre_Dark", "{82EB9A4C4D6202FC}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_MedicalCentre_Dark.emat");
		s_mMaterials.Insert("Symbol_None", "{CDF07940DF6EEEA1}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_None.emat");
		s_mMaterials.Insert("Symbol_Recon", "{A70124162F15D000}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Recon.emat");
		s_mMaterials.Insert("Symbol_Recon_Dark", "{50E3C06E936315BF}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Recon_Dark.emat");
		s_mMaterials.Insert("Symbol_Signals", "{ECE84E3A70D7E2E6}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Signals.emat");
		s_mMaterials.Insert("Symbol_Signals_Dark", "{6211442C77272AB3}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Signals_Dark.emat");
		s_mMaterials.Insert("Symbol_Supply", "{BB790440EF2602B7}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Supply.emat");
		s_mMaterials.Insert("Symbol_Supply_Dark", "{48C2281154E20D9D}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Supply_Dark.emat");
		s_mMaterials.Insert("Symbol_Transport", "{E9B1916C84BC2362}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Transport.emat");
		s_mMaterials.Insert("Symbol_Transport_Dark", "{93D04F19FF8DC3C3}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Symbol_Transport_Dark.emat");
		s_mMaterials.Insert("Plate_0", "{9ED0C8A0E8805D6E}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_0_Dark.emat");
		s_mMaterials.Insert("Plate_1", "{74F26A74D5953C47}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_1_Dark.emat");
		s_mMaterials.Insert("Plate_2", "{69E5555962BD2E70}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_2_Dark.emat");
		s_mMaterials.Insert("Plate_3", "{D347FF235E764422}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_3_Dark.emat");
		s_mMaterials.Insert("Plate_4", "{E3D57549BEEDCF3C}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_4_Dark.emat");
		s_mMaterials.Insert("Plate_5", "{725A0A5A2C3230BC}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_5_Dark.emat");
		s_mMaterials.Insert("Plate_6", "{1DDC2B42FA71D885}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_6_Dark.emat");
		s_mMaterials.Insert("Plate_7", "{70447C6A4B9C403D}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_7_Dark.emat");
		s_mMaterials.Insert("Plate_8", "{C0F2B35BF5BEA132}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_8_Dark.emat");
		s_mMaterials.Insert("Plate_9", "{704B2C7521AFF272}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_9_Dark.emat");
		s_mMaterials.Insert("Plate_Blank", "{DF50C4D049A6E52B}Assets/Vehicles/Wheeled/Unimog/Data/Signs/Sign_Blank.emat");
		s_mMaterials.Insert("Emblem_Crystal", "{F26D3C1C31704345}Assets/Vehicles/Wheeled/Unimog/Data/Emblem_Crystal.emat");
		s_mMaterials.Insert("Emblem_Cross", "{3E5733F821D118AE}Assets/Vehicles/Wheeled/Unimog/Data/Emblem_Cross.emat");
	}
}
