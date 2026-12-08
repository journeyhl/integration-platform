with DataPushLog as (
	select Email
	 , max(LastChecked) LastChecked
from klaviyo.DataPushLog
group by Email
)
,
PotentialDuplicates as (
select d.Email KlaviyoEmail
	 , d.KlaviyoID
	 , d.Action
	 , d.FieldsAdded
	 , d.FieldsChanged
	 , d.SentUpdate
	 , d.ConsentUpdate
	 , d.LastChecked KlaviyoLastChecked
	 , c.*
from klaviyo.DataPushLog d
inner join ucmiraw.HubspotCustomers c on d.Email = c.Email
where action = 'Create'
and d.LastChecked >= getdate()-5
and c.FirstName is not null and c.LastName is not null
)
, TopLevel as(
	select distinct top 250 'Create' Action
		, c.*
		, pe.ID KlaviyoID
		, pe.PhoneNumber PhoneNumber_email
		, pe.Email Email_email
		, pe.FirstName FirstName_email
		, pe.LastName LastName_email
		, pe.Name Name_email
		, pe.Organization Organization_email
		, pe.Locale Locale_email
		, pe.RawPhoneNumber RawPhoneNumber_email
		, pe.Title Title_email
		, pe.ExternalID ExternalID_email
		, pe.Created Created_email
		, pe.Updated Updated_email
		, pe.JoinedGroupAt JoinedGroupAt_email
		, pe.LastEventDate LastEventDate_email
		, pep.AcceptsMarketing AcceptsMarketing_email
		, pep.ShopifyTags ShopifyTags_email
		, pep.DateCreated DateCreated_email
		, pep.LastMailedDate LastMailedDate_email
		, pep.LastOpenedDate LastOpenedDate_email
, pep.Consent Consent_email
, pep.ConsentTimestamp ConsentTimestamp_email
		, pep.Source Source_email
		, pep.PhoneNumberRegion PhoneNumberRegion_email
		, pep.HubspotRecordID HubspotRecordID_email
		, pep.LeadStatusPhone LeadStatusPhone_email
		, pep.ContactOwnerPhone ContactOwnerPhone_email
		, pep.Timestamp Timestamp_email
		, pep.CreativeID CreativeID_email
		, pep.SMSAttentiveSignup SMSAttentiveSignup_email
, pep.SMSConsentMethod SMSConsentMethod_email
, pep.ConsentMethod ConsentMethod_email
, pep.ConsentFormID ConsentFormID_email
, pep.ConsentFormVersion ConsentFormVersion_email
		, pep.ExpectedDateOfNextOrder ExpectedDateOfNextOrder_email
		, pep.UTMSource UTMSource_email
		, pep.UTMMedium UTMMedium_email
		, pep.UTMCampaign UTMCampaign_email
		, pep.ShoppingFor ShoppingFor_email
		, pep.MobilityIssues MobilityIssues_email
		, pep.Features Features_email
		, pep.Brand Brand_email
		, pep.VeteranStatus VeteranStatus_email
		, pep.Birthday Birthday_email
		, pep.Clicks Clicks_email
		, pep.Opens Opens_email
		, pep.FullName FullName_email
		, pep.CustomerID CustomerID_email
		, pep.MothersDayOptOut MothersDayOptOut_email
		, pep.NumberOfOrders NumberOfOrders_email
		, pep.Latitude Latitude_email
		, pep.Longitude Longitude_email
		, pep.InitialSource InitialSource_email
		, pep.LastSource LastSource_email
		, pep.StoreInterest StoreInterest_email
		, pep.Coupon Coupon_email
		, pep.OkendoFamilyName OkendoFamilyName_email
		, pep.OkendoGivenName OkendoGivenName_email
		, pep.Product Product_email
		, pep.UTMContent UTMContent_email
		, pep.UtmTerm UTMTerm_email
		, pep.Company Company_email
		, pep.HubspotOriginalSource HubspotOriginalSource_email
		, pep.HubspotOriginalSourceDrillDown1 HubspotOriginalSourceDrillDown1_email
		, pep.HubspotOriginalSourceDrillDown2 HubspotOriginalSourceDrillDown2_email
		, pep.ProductForYouOrSomeoneElse ProductForYouOrSomeoneElse_email
		, pep.PrimaryProductUser PrimaryProductUser_email
		, pep.TypeOfFirstEngagement TypeOfFirstEngagement_email
		, pep.LeadSource LeadSource_email
		, pep.BreadFinanceOutcome BreadFinanceOutcome_email
		, pep.ShippingState ShippingState_email
		, pep.ShippingZip ShippingZip_email
		, pep.TextOptIn TextOptIn_email
		, pep.EmailOption EmailOption_email
		, pep.MemberHasAccessedPrivateContent MemberHasAccessedPrivateContent_email
		, pep.LegalBasis LegalBasis_email
		, pep.OkendoNumberOfSurveyResponses OkendoNumberOfSurveyResponses_email
		, pep.AmazonInterest AmazonInterest_email
		, pep.LastReferringDomain LastReferringDomain_email
		, pep.InterestedInCategory InterestedInCategory_email
		, pep.HasReceivedDigitalCatalog HasReceivedDigitalCatalog_email
		, pep.AmazonOrStore AmazonOrStore_email
		, pep.FathersDayOptOut FathersDayOptOut_email
		, pep.InitialReferringDomain InitialReferringDomain_email
		, pep.LastContactedOnPhone LastContactedOnPhone_email
		, pep.OkendoAverageReviewRating OkendoAverageReviewRating_email
		, pep.OkendoHasSubmittedMedia OkendoHasSubmittedMedia_email
		, pep.OkendoLatestReviewRating OkendoLatestReviewRating_email
		, pep.OkendoNumberOfReviews OkendoNumberOfReviews_email
		, pep.OkendoAverageReviewSentiment OkendoAverageReviewSentiment_email
		, pep.OkendoLatestReviewSentiment OkendoLatestReviewSentiment_email
		, pep.UserStatus UserStatus_email
		, pep.AdditionalEmail AdditionalEmail_email
		, pep.CallDisposition CallDisposition_email
		, pep.DateOrderPlaced DateOrderPlaced_email
		, pep.RepEmail RepEmail_email
		, pep.Unengaged Unengaged_email
		, pep.OkendoLatestNPSCategory OkendoLatestNPSCategory_email
		, pep.OkendoLatestNPS OkendoLatestNPS_email
		, pep.OkendoLatestNPSDate OkendoLatestNPSDate_email
		, pep.TypeOfFirstEngagementHubspot TypeOfFirstEngagementHubspot_email
		, pep.ItemDescription ItemDescription_email
		, pep.Undefined Undefined_email
		, pep.UgcFreeItem UgcFreeItem_email
		, pep.CompanyID CompanyID_email
		, pep.EmailContentPreference EmailContentPreference_email
	 , pes.Mkt_Email_CanReceiveEmail Mkt_Email_CanReceiveEmail_email
, pes.Mkt_Email_Consent Mkt_Email_Consent_email
, pes.Mkt_Email_ConsentTimestamp Mkt_Email_ConsentTimestamp_email
	 , pes.Mkt_Email_LastUpdated Mkt_Email_LastUpdated_email
	 , pes.Mkt_Email_Method Mkt_Email_Method_email
	 , pes.Mkt_Email_MethodDetail Mkt_Email_MethodDetail_email
	 , pes.Mkt_Email_CustomMethodDetail Mkt_Email_CustomMethodDetail_email
	 , pes.Mkt_Email_DoubleOptin Mkt_Email_DoubleOptin_email
, pes.OpenTrk_Email_Consent OpenTrk_Email_Consent_email
, pes.OpenTrk_Email_ConsentTimestamp OpenTrk_Email_ConsentTimestamp_email
	 , pes.OpenTrk_Email_LastUpdated OpenTrk_Email_LastUpdated_email
	 , pes.OpenTrk_Email_CreatedTimestamp OpenTrk_Email_CreatedTimestamp_email
	 , pes.OpenTrk_Email_Metadata OpenTrk_Email_Metadata_email
	 , pes.OpenTrk_Email_CanReceive OpenTrk_Email_CanReceive_email
	 , pes.OpenTrk_Email_ValidUntil OpenTrk_Email_ValidUntil_email
, pes.ClickTrk_Email_Consent ClickTrk_Email_Consent_email
, pes.ClickTrk_Email_ConsentTimestamp ClickTrk_Email_ConsentTimestamp_email
	 , pes.ClickTrk_Email_LastUpdated ClickTrk_Email_LastUpdated_email
	 , pes.ClickTrk_Email_CreatedTimestamp ClickTrk_Email_CreatedTimestamp_email
	 , pes.ClickTrk_Email_Metadata ClickTrk_Email_Metadata_email
	 , pes.ClickTrk_Email_CanReceive ClickTrk_Email_CanReceive_email
	 , pes.ClickTrk_Email_ValidUntil ClickTrk_Email_ValidUntil_email
	 , pes.Mkt_SMS_CanReceiveSMS Mkt_SMS_CanReceiveSMS_email
, pes.Mkt_SMS_Consent Mkt_SMS_Consent_email
, pes.Mkt_SMS_ConsentTimestamp Mkt_SMS_ConsentTimestamp_email
	 , pes.Mkt_SMS_Method Mkt_SMS_Method_email
	 , pes.Mkt_SMS_MethodDetail Mkt_SMS_MethodDetail_email
	 , pes.Mkt_SMS_LastUpdated Mkt_SMS_LastUpdated_email
	 , pes.Txn_SMS_CanReceiveSMS Txn_SMS_CanReceiveSMS_email
, pes.Txn_SMS_Consent Txn_SMS_Consent_email
, pes.Txn_SMS_ConsentTimestamp Txn_SMS_ConsentTimestamp_email
	 , pes.Txn_SMS_Method Txn_SMS_Method_email
	 , pes.Txn_SMS_MethodDetail Txn_SMS_MethodDetail_email
	 , pes.Txn_SMS_LastUpdated Txn_SMS_LastUpdated_email
	 , pes.Mkt_Push_CanReceivePush Mkt_Push_CanReceivePush_email
, pes.Mkt_Push_Consent Mkt_Push_Consent_email
, pes.Mkt_Push_ConsentTimestamp Mkt_Push_ConsentTimestamp_email



		, pp.PhoneNumber PhoneNumber_phone
		, pp.Email Email_phone
		, pp.FirstName FirstName_phone
		, pp.LastName LastName_phone
		, pp.Name Name_phone
		, pp.Organization Organization_phone
		, pp.Locale Locale_phone
		, pp.RawPhoneNumber RawPhoneNumber_phone
		, pp.Title Title_phone
		, pp.ExternalID ExternalID_phone
		, pp.Created Created_phone
		, pp.Updated Updated_phone
		, pp.JoinedGroupAt JoinedGroupAt_phone
		, pp.LastEventDate LastEventDate_phone
     , ppp.AcceptsMarketing AcceptsMarketing_phone
     , ppp.ShopifyTags ShopifyTags_phone
     , ppp.DateCreated DateCreated_phone
     , ppp.LastMailedDate LastMailedDate_phone
     , ppp.LastOpenedDate LastOpenedDate_phone
, ppp.Consent Consent_phone
, ppp.ConsentTimestamp ConsentTimestamp_phone
     , ppp.Source Source_phone
     , ppp.PhoneNumberRegion PhoneNumberRegion_phone
     , ppp.HubspotRecordID HubspotRecordID_phone
     , ppp.LeadStatusPhone LeadStatusPhone_phone
     , ppp.ContactOwnerPhone ContactOwnerPhone_phone
     , ppp.Timestamp Timestamp_phone
     , ppp.CreativeID CreativeID_phone
, ppp.SMSAttentiveSignup SMSAttentiveSignup_phone
, ppp.SMSConsentMethod SMSConsentMethod_phone
, ppp.ConsentMethod ConsentMethod_phone
, ppp.ConsentFormID ConsentFormID_phone
, ppp.ConsentFormVersion ConsentFormVersion_phone
     , ppp.ExpectedDateOfNextOrder ExpectedDateOfNextOrder_phone
     , ppp.UTMSource UTMSource_phone
     , ppp.UTMMedium UTMMedium_phone
     , ppp.UTMCampaign UTMCampaign_phone
     , ppp.ShoppingFor ShoppingFor_phone
     , ppp.MobilityIssues MobilityIssues_phone
     , ppp.Features Features_phone
     , ppp.Brand Brand_phone
     , ppp.VeteranStatus VeteranStatus_phone
     , ppp.Birthday Birthday_phone
     , ppp.Clicks Clicks_phone
     , ppp.Opens Opens_phone
     , ppp.FullName FullName_phone
     , ppp.CustomerID CustomerID_phone
     , ppp.MothersDayOptOut MothersDayOptOut_phone
     , ppp.NumberOfOrders NumberOfOrders_phone
     , ppp.Latitude Latitude_phone
     , ppp.Longitude Longitude_phone
     , ppp.InitialSource InitialSource_phone
     , ppp.LastSource LastSource_phone
     , ppp.StoreInterest StoreInterest_phone
     , ppp.Coupon Coupon_phone
     , ppp.OkendoFamilyName OkendoFamilyName_phone
     , ppp.OkendoGivenName OkendoGivenName_phone
     , ppp.Product Product_phone
     , ppp.UTMContent UTMContent_phone
     , ppp.UtmTerm UTMTerm_phone
     , ppp.Company Company_phone
     , ppp.HubspotOriginalSource HubspotOriginalSource_phone
     , ppp.HubspotOriginalSourceDrillDown1 HubspotOriginalSourceDrillDown1_phone
     , ppp.HubspotOriginalSourceDrillDown2 HubspotOriginalSourceDrillDown2_phone
     , ppp.ProductForYouOrSomeoneElse ProductForYouOrSomeoneElse_phone
     , ppp.PrimaryProductUser PrimaryProductUser_phone
     , ppp.TypeOfFirstEngagement TypeOfFirstEngagement_phone
     , ppp.LeadSource LeadSource_phone
     , ppp.BreadFinanceOutcome BreadFinanceOutcome_phone
     , ppp.ShippingState ShippingState_phone
     , ppp.ShippingZip ShippingZip_phone
     , ppp.TextOptIn TextOptIn_phone
     , ppp.EmailOption EmailOption_phone
     , ppp.MemberHasAccessedPrivateContent MemberHasAccessedPrivateContent_phone
     , ppp.LegalBasis LegalBasis_phone
     , ppp.OkendoNumberOfSurveyResponses OkendoNumberOfSurveyResponses_phone
     , ppp.AmazonInterest AmazonInterest_phone
     , ppp.LastReferringDomain LastReferringDomain_phone
     , ppp.InterestedInCategory InterestedInCategory_phone
     , ppp.HasReceivedDigitalCatalog HasReceivedDigitalCatalog_phone
     , ppp.AmazonOrStore AmazonOrStore_phone
     , ppp.FathersDayOptOut FathersDayOptOut_phone
     , ppp.InitialReferringDomain InitialReferringDomain_phone
     , ppp.LastContactedOnPhone LastContactedOnPhone_phone
     , ppp.OkendoAverageReviewRating OkendoAverageReviewRating_phone
     , ppp.OkendoHasSubmittedMedia OkendoHasSubmittedMedia_phone
     , ppp.OkendoLatestReviewRating OkendoLatestReviewRating_phone
     , ppp.OkendoNumberOfReviews OkendoNumberOfReviews_phone
     , ppp.OkendoAverageReviewSentiment OkendoAverageReviewSentiment_phone
     , ppp.OkendoLatestReviewSentiment OkendoLatestReviewSentiment_phone
     , ppp.UserStatus UserStatus_phone
     , ppp.AdditionalEmail AdditionalEmail_phone
     , ppp.CallDisposition CallDisposition_phone
     , ppp.DateOrderPlaced DateOrderPlaced_phone
     , ppp.RepEmail RepEmail_phone
     , ppp.Unengaged Unengaged_phone
     , ppp.OkendoLatestNPSCategory OkendoLatestNPSCategory_phone
     , ppp.OkendoLatestNPS OkendoLatestNPS_phone
     , ppp.OkendoLatestNPSDate OkendoLatestNPSDate_phone
     , ppp.TypeOfFirstEngagementHubspot TypeOfFirstEngagementHubspot_phone
     , ppp.ItemDescription ItemDescription_phone
     , ppp.Undefined Undefined_phone
     , ppp.UgcFreeItem UgcFreeItem_phone
     , ppp.CompanyID CompanyID_phone
     , ppp.EmailContentPreference EmailContentPreference_phone

	 , pps.Mkt_Email_CanReceiveEmail Mkt_Email_CanReceiveEmail_phone
, pps.Mkt_Email_Consent Mkt_Email_Consent_phone
, pps.Mkt_Email_ConsentTimestamp Mkt_Email_ConsentTimestamp_phone
	 , pps.Mkt_Email_LastUpdated Mkt_Email_LastUpdated_phone
	 , pps.Mkt_Email_Method Mkt_Email_Method_phone
	 , pps.Mkt_Email_MethodDetail Mkt_Email_MethodDetail_phone
	 , pps.Mkt_Email_CustomMethodDetail Mkt_Email_CustomMethodDetail_phone
	 , pps.Mkt_Email_DoubleOptin Mkt_Email_DoubleOptin_phone
, pps.OpenTrk_Email_Consent OpenTrk_Email_Consent_phone
, pps.OpenTrk_Email_ConsentTimestamp OpenTrk_Email_ConsentTimestamp_phone
	 , pps.OpenTrk_Email_LastUpdated OpenTrk_Email_LastUpdated_phone
	 , pps.OpenTrk_Email_CreatedTimestamp OpenTrk_Email_CreatedTimestamp_phone
	 , pps.OpenTrk_Email_Metadata OpenTrk_Email_Metadata_phone
	 , pps.OpenTrk_Email_CanReceive OpenTrk_Email_CanReceive_phone
	 , pps.OpenTrk_Email_ValidUntil OpenTrk_Email_ValidUntil_phone
, pps.ClickTrk_Email_Consent ClickTrk_Email_Consent_phone
, pps.ClickTrk_Email_ConsentTimestamp ClickTrk_Email_ConsentTimestamp_phone
	 , pps.ClickTrk_Email_LastUpdated ClickTrk_Email_LastUpdated_phone
	 , pps.ClickTrk_Email_CreatedTimestamp ClickTrk_Email_CreatedTimestamp_phone
	 , pps.ClickTrk_Email_Metadata ClickTrk_Email_Metadata_phone
	 , pps.ClickTrk_Email_CanReceive ClickTrk_Email_CanReceive_phone
	 , pps.ClickTrk_Email_ValidUntil ClickTrk_Email_ValidUntil_phone
	 , pps.Mkt_SMS_CanReceiveSMS Mkt_SMS_CanReceiveSMS_phone
, pps.Mkt_SMS_Consent Mkt_SMS_Consent_phone
, pps.Mkt_SMS_ConsentTimestamp Mkt_SMS_ConsentTimestamp_phone
	 , pps.Mkt_SMS_Method Mkt_SMS_Method_phone
	 , pps.Mkt_SMS_MethodDetail Mkt_SMS_MethodDetail_phone
	 , pps.Mkt_SMS_LastUpdated Mkt_SMS_LastUpdated_phone
	 , pps.Txn_SMS_CanReceiveSMS Txn_SMS_CanReceiveSMS_phone
, pps.Txn_SMS_Consent Txn_SMS_Consent_phone
, pps.Txn_SMS_ConsentTimestamp Txn_SMS_ConsentTimestamp_phone
	 , pps.Txn_SMS_Method Txn_SMS_Method_phone
	 , pps.Txn_SMS_MethodDetail Txn_SMS_MethodDetail_phone
	 , pps.Txn_SMS_LastUpdated Txn_SMS_LastUpdated_phone
	 , pps.Mkt_Push_CanReceivePush Mkt_Push_CanReceivePush_phone
, pps.Mkt_Push_Consent Mkt_Push_Consent_phone
, pps.Mkt_Push_ConsentTimestamp Mkt_Push_ConsentTimestamp_phone
, ese.Reason SuppressionReason_email
, ese.Timestamp SuppressionTimestamp_email
, esp.Reason SuppressionReason_phone
, esp.Timestamp SuppressionTimestamp_phone
	from ucmiraw.HubspotCustomers c
	left join klaviyo.ProfileHeader pe on c.Email = pe.Email
	left join klaviyo.ProfileProperties pep on pe.ID = pep.ID
	left join klaviyo.ProfileSubscriptions pes on pe.ID = pes.ID
	left join klaviyo.ProfileHeader pp on c.PhoneNumberFmt = pp.PhoneNumber or c.PhoneNumber = pp.RawPhoneNumber
	left join klaviyo.ProfileProperties ppp on pp.ID = ppp.ID
	left join klaviyo.ProfileSubscriptions pps on pp.ID = pps.ID
	left join klaviyo.EmailSuppressions ese on pe.ID = ese.ID
	left join klaviyo.EmailSuppressions esp on pp.ID = esp.ID
	where (pe.Email is null and pp.PhoneNumber is null and pp.RawPhoneNumber is null)
	and c.Email is not null and right(c.Email, 8) != '@zap.com' and c.email != ''	
	and (c.Marketingcontactstatus in('Marketing Contact', 'true')
	or c.EmailOption = 'Opt-In'
	or c.EmailLastUpdatedDatetime is not null
	or c.AcceptsMarketing = 'true'
	)
	union
	select distinct 'Update' Action
		, c.*
		, pe.ID KlaviyoID
		, pe.PhoneNumber PhoneNumber_email
		, pe.Email Email_email
		, pe.FirstName FirstName_email
		, pe.LastName LastName_email
		, pe.Name Name_email
		, pe.Organization Organization_email
		, pe.Locale Locale_email
		, pe.RawPhoneNumber RawPhoneNumber_email
		, pe.Title Title_email
		, pe.ExternalID ExternalID_email
		, pe.Created Created_email
		, pe.Updated Updated_email
		, pe.JoinedGroupAt JoinedGroupAt_email
		, pe.LastEventDate LastEventDate_email
		, pep.AcceptsMarketing AcceptsMarketing_email
		, pep.ShopifyTags ShopifyTags_email
		, pep.DateCreated DateCreated_email
		, pep.LastMailedDate LastMailedDate_email
		, pep.LastOpenedDate LastOpenedDate_email
, pep.Consent Consent_email
, pep.ConsentTimestamp ConsentTimestamp_email
		, pep.Source Source_email
		, pep.PhoneNumberRegion PhoneNumberRegion_email
		, pep.HubspotRecordID HubspotRecordID_email
		, pep.LeadStatusPhone LeadStatusPhone_email
		, pep.ContactOwnerPhone ContactOwnerPhone_email
		, pep.Timestamp Timestamp_email
		, pep.CreativeID CreativeID_email
		, pep.SMSAttentiveSignup SMSAttentiveSignup_email
, pep.SMSConsentMethod SMSConsentMethod_email
, pep.ConsentMethod ConsentMethod_email
, pep.ConsentFormID ConsentFormID_email
, pep.ConsentFormVersion ConsentFormVersion_email
		, pep.ExpectedDateOfNextOrder ExpectedDateOfNextOrder_email
		, pep.UTMSource UTMSource_email
		, pep.UTMMedium UTMMedium_email
		, pep.UTMCampaign UTMCampaign_email
		, pep.ShoppingFor ShoppingFor_email
		, pep.MobilityIssues MobilityIssues_email
		, pep.Features Features_email
		, pep.Brand Brand_email
		, pep.VeteranStatus VeteranStatus_email
		, pep.Birthday Birthday_email
		, pep.Clicks Clicks_email
		, pep.Opens Opens_email
		, pep.FullName FullName_email
		, pep.CustomerID CustomerID_email
		, pep.MothersDayOptOut MothersDayOptOut_email
		, pep.NumberOfOrders NumberOfOrders_email
		, pep.Latitude Latitude_email
		, pep.Longitude Longitude_email
		, pep.InitialSource InitialSource_email
		, pep.LastSource LastSource_email
		, pep.StoreInterest StoreInterest_email
		, pep.Coupon Coupon_email
		, pep.OkendoFamilyName OkendoFamilyName_email
		, pep.OkendoGivenName OkendoGivenName_email
		, pep.Product Product_email
		, pep.UTMContent UTMContent_email
		, pep.UtmTerm UTMTerm_email
		, pep.Company Company_email
		, pep.HubspotOriginalSource HubspotOriginalSource_email
		, pep.HubspotOriginalSourceDrillDown1 HubspotOriginalSourceDrillDown1_email
		, pep.HubspotOriginalSourceDrillDown2 HubspotOriginalSourceDrillDown2_email
		, pep.ProductForYouOrSomeoneElse ProductForYouOrSomeoneElse_email
		, pep.PrimaryProductUser PrimaryProductUser_email
		, pep.TypeOfFirstEngagement TypeOfFirstEngagement_email
		, pep.LeadSource LeadSource_email
		, pep.BreadFinanceOutcome BreadFinanceOutcome_email
		, pep.ShippingState ShippingState_email
		, pep.ShippingZip ShippingZip_email
		, pep.TextOptIn TextOptIn_email
		, pep.EmailOption EmailOption_email
		, pep.MemberHasAccessedPrivateContent MemberHasAccessedPrivateContent_email
		, pep.LegalBasis LegalBasis_email
		, pep.OkendoNumberOfSurveyResponses OkendoNumberOfSurveyResponses_email
		, pep.AmazonInterest AmazonInterest_email
		, pep.LastReferringDomain LastReferringDomain_email
		, pep.InterestedInCategory InterestedInCategory_email
		, pep.HasReceivedDigitalCatalog HasReceivedDigitalCatalog_email
		, pep.AmazonOrStore AmazonOrStore_email
		, pep.FathersDayOptOut FathersDayOptOut_email
		, pep.InitialReferringDomain InitialReferringDomain_email
		, pep.LastContactedOnPhone LastContactedOnPhone_email
		, pep.OkendoAverageReviewRating OkendoAverageReviewRating_email
		, pep.OkendoHasSubmittedMedia OkendoHasSubmittedMedia_email
		, pep.OkendoLatestReviewRating OkendoLatestReviewRating_email
		, pep.OkendoNumberOfReviews OkendoNumberOfReviews_email
		, pep.OkendoAverageReviewSentiment OkendoAverageReviewSentiment_email
		, pep.OkendoLatestReviewSentiment OkendoLatestReviewSentiment_email
		, pep.UserStatus UserStatus_email
		, pep.AdditionalEmail AdditionalEmail_email
		, pep.CallDisposition CallDisposition_email
		, pep.DateOrderPlaced DateOrderPlaced_email
		, pep.RepEmail RepEmail_email
		, pep.Unengaged Unengaged_email
		, pep.OkendoLatestNPSCategory OkendoLatestNPSCategory_email
		, pep.OkendoLatestNPS OkendoLatestNPS_email
		, pep.OkendoLatestNPSDate OkendoLatestNPSDate_email
		, pep.TypeOfFirstEngagementHubspot TypeOfFirstEngagementHubspot_email
		, pep.ItemDescription ItemDescription_email
		, pep.Undefined Undefined_email
		, pep.UgcFreeItem UgcFreeItem_email
		, pep.CompanyID CompanyID_email
		, pep.EmailContentPreference EmailContentPreference_email
, pes.Mkt_Email_CanReceiveEmail Mkt_Email_CanReceiveEmail_email
, pes.Mkt_Email_Consent Mkt_Email_Consent_email
, pes.Mkt_Email_ConsentTimestamp Mkt_Email_ConsentTimestamp_email
	 , pes.Mkt_Email_LastUpdated Mkt_Email_LastUpdated_email
	 , pes.Mkt_Email_Method Mkt_Email_Method_email
	 , pes.Mkt_Email_MethodDetail Mkt_Email_MethodDetail_email
	 , pes.Mkt_Email_CustomMethodDetail Mkt_Email_CustomMethodDetail_email
	 , pes.Mkt_Email_DoubleOptin Mkt_Email_DoubleOptin_email
, pes.OpenTrk_Email_Consent OpenTrk_Email_Consent_email
, pes.OpenTrk_Email_ConsentTimestamp OpenTrk_Email_ConsentTimestamp_email
	 , pes.OpenTrk_Email_LastUpdated OpenTrk_Email_LastUpdated_email
	 , pes.OpenTrk_Email_CreatedTimestamp OpenTrk_Email_CreatedTimestamp_email
	 , pes.OpenTrk_Email_Metadata OpenTrk_Email_Metadata_email
	 , pes.OpenTrk_Email_CanReceive OpenTrk_Email_CanReceive_email
	 , pes.OpenTrk_Email_ValidUntil OpenTrk_Email_ValidUntil_email
, pes.ClickTrk_Email_Consent ClickTrk_Email_Consent_email
, pes.ClickTrk_Email_ConsentTimestamp ClickTrk_Email_ConsentTimestamp_email
	 , pes.ClickTrk_Email_LastUpdated ClickTrk_Email_LastUpdated_email
	 , pes.ClickTrk_Email_CreatedTimestamp ClickTrk_Email_CreatedTimestamp_email
	 , pes.ClickTrk_Email_Metadata ClickTrk_Email_Metadata_email
	 , pes.ClickTrk_Email_CanReceive ClickTrk_Email_CanReceive_email
	 , pes.ClickTrk_Email_ValidUntil ClickTrk_Email_ValidUntil_email
	 , pes.Mkt_SMS_CanReceiveSMS Mkt_SMS_CanReceiveSMS_email
, pes.Mkt_SMS_Consent Mkt_SMS_Consent_email
, pes.Mkt_SMS_ConsentTimestamp Mkt_SMS_ConsentTimestamp_email
	 , pes.Mkt_SMS_Method Mkt_SMS_Method_email
	 , pes.Mkt_SMS_MethodDetail Mkt_SMS_MethodDetail_email
	 , pes.Mkt_SMS_LastUpdated Mkt_SMS_LastUpdated_email
	 , pes.Txn_SMS_CanReceiveSMS Txn_SMS_CanReceiveSMS_email
, pes.Txn_SMS_Consent Txn_SMS_Consent_email
, pes.Txn_SMS_ConsentTimestamp Txn_SMS_ConsentTimestamp_email
	 , pes.Txn_SMS_Method Txn_SMS_Method_email
	 , pes.Txn_SMS_MethodDetail Txn_SMS_MethodDetail_email
	 , pes.Txn_SMS_LastUpdated Txn_SMS_LastUpdated_email
	 , pes.Mkt_Push_CanReceivePush Mkt_Push_CanReceivePush_email
, pes.Mkt_Push_Consent Mkt_Push_Consent_email
, pes.Mkt_Push_ConsentTimestamp Mkt_Push_ConsentTimestamp_email



		, pp.PhoneNumber PhoneNumber_phone
		, pp.Email Email_phone
		, pp.FirstName FirstName_phone
		, pp.LastName LastName_phone
		, pp.Name Name_phone
		, pp.Organization Organization_phone
		, pp.Locale Locale_phone
		, pp.RawPhoneNumber RawPhoneNumber_phone
		, pp.Title Title_phone
		, pp.ExternalID ExternalID_phone
		, pp.Created Created_phone
		, pp.Updated Updated_phone
		, pp.JoinedGroupAt JoinedGroupAt_phone
		, pp.LastEventDate LastEventDate_phone
     , ppp.AcceptsMarketing AcceptsMarketing_phone
     , ppp.ShopifyTags ShopifyTags_phone
     , ppp.DateCreated DateCreated_phone
     , ppp.LastMailedDate LastMailedDate_phone
     , ppp.LastOpenedDate LastOpenedDate_phone
, ppp.Consent Consent_phone
, ppp.ConsentTimestamp ConsentTimestamp_phone
     , ppp.Source Source_phone
     , ppp.PhoneNumberRegion PhoneNumberRegion_phone
     , ppp.HubspotRecordID HubspotRecordID_phone
     , ppp.LeadStatusPhone LeadStatusPhone_phone
     , ppp.ContactOwnerPhone ContactOwnerPhone_phone
     , ppp.Timestamp Timestamp_phone
     , ppp.CreativeID CreativeID_phone
     , ppp.SMSAttentiveSignup SMSAttentiveSignup_phone
, ppp.SMSConsentMethod SMSConsentMethod_phone
, ppp.ConsentMethod ConsentMethod_phone
, ppp.ConsentFormID ConsentFormID_phone
, ppp.ConsentFormVersion ConsentFormVersion_phone
     , ppp.ExpectedDateOfNextOrder ExpectedDateOfNextOrder_phone
     , ppp.UTMSource UTMSource_phone
     , ppp.UTMMedium UTMMedium_phone
     , ppp.UTMCampaign UTMCampaign_phone
     , ppp.ShoppingFor ShoppingFor_phone
     , ppp.MobilityIssues MobilityIssues_phone
     , ppp.Features Features_phone
     , ppp.Brand Brand_phone
     , ppp.VeteranStatus VeteranStatus_phone
     , ppp.Birthday Birthday_phone
     , ppp.Clicks Clicks_phone
     , ppp.Opens Opens_phone
     , ppp.FullName FullName_phone
     , ppp.CustomerID CustomerID_phone
     , ppp.MothersDayOptOut MothersDayOptOut_phone
     , ppp.NumberOfOrders NumberOfOrders_phone
     , ppp.Latitude Latitude_phone
     , ppp.Longitude Longitude_phone
     , ppp.InitialSource InitialSource_phone
     , ppp.LastSource LastSource_phone
     , ppp.StoreInterest StoreInterest_phone
     , ppp.Coupon Coupon_phone
     , ppp.OkendoFamilyName OkendoFamilyName_phone
     , ppp.OkendoGivenName OkendoGivenName_phone
     , ppp.Product Product_phone
     , ppp.UTMContent UTMContent_phone
     , ppp.UtmTerm UTMTerm_phone
     , ppp.Company Company_phone
     , ppp.HubspotOriginalSource HubspotOriginalSource_phone
     , ppp.HubspotOriginalSourceDrillDown1 HubspotOriginalSourceDrillDown1_phone
     , ppp.HubspotOriginalSourceDrillDown2 HubspotOriginalSourceDrillDown2_phone
     , ppp.ProductForYouOrSomeoneElse ProductForYouOrSomeoneElse_phone
     , ppp.PrimaryProductUser PrimaryProductUser_phone
     , ppp.TypeOfFirstEngagement TypeOfFirstEngagement_phone
     , ppp.LeadSource LeadSource_phone
     , ppp.BreadFinanceOutcome BreadFinanceOutcome_phone
     , ppp.ShippingState ShippingState_phone
     , ppp.ShippingZip ShippingZip_phone
     , ppp.TextOptIn TextOptIn_phone
     , ppp.EmailOption EmailOption_phone
     , ppp.MemberHasAccessedPrivateContent MemberHasAccessedPrivateContent_phone
     , ppp.LegalBasis LegalBasis_phone
     , ppp.OkendoNumberOfSurveyResponses OkendoNumberOfSurveyResponses_phone
     , ppp.AmazonInterest AmazonInterest_phone
     , ppp.LastReferringDomain LastReferringDomain_phone
     , ppp.InterestedInCategory InterestedInCategory_phone
     , ppp.HasReceivedDigitalCatalog HasReceivedDigitalCatalog_phone
     , ppp.AmazonOrStore AmazonOrStore_phone
     , ppp.FathersDayOptOut FathersDayOptOut_phone
     , ppp.InitialReferringDomain InitialReferringDomain_phone
     , ppp.LastContactedOnPhone LastContactedOnPhone_phone
     , ppp.OkendoAverageReviewRating OkendoAverageReviewRating_phone
     , ppp.OkendoHasSubmittedMedia OkendoHasSubmittedMedia_phone
     , ppp.OkendoLatestReviewRating OkendoLatestReviewRating_phone
     , ppp.OkendoNumberOfReviews OkendoNumberOfReviews_phone
     , ppp.OkendoAverageReviewSentiment OkendoAverageReviewSentiment_phone
     , ppp.OkendoLatestReviewSentiment OkendoLatestReviewSentiment_phone
     , ppp.UserStatus UserStatus_phone
     , ppp.AdditionalEmail AdditionalEmail_phone
     , ppp.CallDisposition CallDisposition_phone
     , ppp.DateOrderPlaced DateOrderPlaced_phone
     , ppp.RepEmail RepEmail_phone
     , ppp.Unengaged Unengaged_phone
     , ppp.OkendoLatestNPSCategory OkendoLatestNPSCategory_phone
     , ppp.OkendoLatestNPS OkendoLatestNPS_phone
     , ppp.OkendoLatestNPSDate OkendoLatestNPSDate_phone
     , ppp.TypeOfFirstEngagementHubspot TypeOfFirstEngagementHubspot_phone
     , ppp.ItemDescription ItemDescription_phone
     , ppp.Undefined Undefined_phone
     , ppp.UgcFreeItem UgcFreeItem_phone
     , ppp.CompanyID CompanyID_phone
     , ppp.EmailContentPreference EmailContentPreference_phone

	 , pps.Mkt_Email_CanReceiveEmail Mkt_Email_CanReceiveEmail_phone
, pps.Mkt_Email_Consent Mkt_Email_Consent_phone
, pps.Mkt_Email_ConsentTimestamp Mkt_Email_ConsentTimestamp_phone
	 , pps.Mkt_Email_LastUpdated Mkt_Email_LastUpdated_phone
	 , pps.Mkt_Email_Method Mkt_Email_Method_phone
	 , pps.Mkt_Email_MethodDetail Mkt_Email_MethodDetail_phone
	 , pps.Mkt_Email_CustomMethodDetail Mkt_Email_CustomMethodDetail_phone
	 , pps.Mkt_Email_DoubleOptin Mkt_Email_DoubleOptin_phone
, pps.OpenTrk_Email_Consent OpenTrk_Email_Consent_phone
, pps.OpenTrk_Email_ConsentTimestamp OpenTrk_Email_ConsentTimestamp_phone
	 , pps.OpenTrk_Email_LastUpdated OpenTrk_Email_LastUpdated_phone
	 , pps.OpenTrk_Email_CreatedTimestamp OpenTrk_Email_CreatedTimestamp_phone
	 , pps.OpenTrk_Email_Metadata OpenTrk_Email_Metadata_phone
	 , pps.OpenTrk_Email_CanReceive OpenTrk_Email_CanReceive_phone
	 , pps.OpenTrk_Email_ValidUntil OpenTrk_Email_ValidUntil_phone
, pps.ClickTrk_Email_Consent ClickTrk_Email_Consent_phone
, pps.ClickTrk_Email_ConsentTimestamp ClickTrk_Email_ConsentTimestamp_phone
	 , pps.ClickTrk_Email_LastUpdated ClickTrk_Email_LastUpdated_phone
	 , pps.ClickTrk_Email_CreatedTimestamp ClickTrk_Email_CreatedTimestamp_phone
	 , pps.ClickTrk_Email_Metadata ClickTrk_Email_Metadata_phone
	 , pps.ClickTrk_Email_CanReceive ClickTrk_Email_CanReceive_phone
	 , pps.ClickTrk_Email_ValidUntil ClickTrk_Email_ValidUntil_phone
	 , pps.Mkt_SMS_CanReceiveSMS Mkt_SMS_CanReceiveSMS_phone
, pps.Mkt_SMS_Consent Mkt_SMS_Consent_phone
, pps.Mkt_SMS_ConsentTimestamp Mkt_SMS_ConsentTimestamp_phone
	 , pps.Mkt_SMS_Method Mkt_SMS_Method_phone
	 , pps.Mkt_SMS_MethodDetail Mkt_SMS_MethodDetail_phone
	 , pps.Mkt_SMS_LastUpdated Mkt_SMS_LastUpdated_phone
	 , pps.Txn_SMS_CanReceiveSMS Txn_SMS_CanReceiveSMS_phone
, pps.Txn_SMS_Consent Txn_SMS_Consent_phone
, pps.Txn_SMS_ConsentTimestamp Txn_SMS_ConsentTimestamp_phone
	 , pps.Txn_SMS_Method Txn_SMS_Method_phone
	 , pps.Txn_SMS_MethodDetail Txn_SMS_MethodDetail_phone
	 , pps.Txn_SMS_LastUpdated Txn_SMS_LastUpdated_phone
	 , pps.Mkt_Push_CanReceivePush Mkt_Push_CanReceivePush_phone
, pps.Mkt_Push_Consent Mkt_Push_Consent_phone
, pps.Mkt_Push_ConsentTimestamp Mkt_Push_ConsentTimestamp_phone
, ese.Reason SuppressionReason_email
, ese.Timestamp SuppressionTimestamp_email
, esp.Reason SuppressionReason_phone
, esp.Timestamp SuppressionTimestamp_phone
	from ucmiraw.HubspotCustomers c
	left join klaviyo.ProfileHeader pe on c.Email = pe.Email
	left join klaviyo.ProfileProperties pep on pe.ID = pep.ID
	left join klaviyo.ProfileSubscriptions pes on pe.ID = pes.ID
	left join klaviyo.ProfileHeader pp on c.PhoneNumberFmt = pp.PhoneNumber
	left join klaviyo.ProfileProperties ppp on pp.ID = ppp.ID
	left join klaviyo.ProfileSubscriptions pps on pp.ID = pps.ID
	left join klaviyo.EmailSuppressions ese on pe.ID = ese.ID
	left join klaviyo.EmailSuppressions esp on pp.ID = esp.ID
	where (pe.Email is not null or pp.Email is not null)
	and c.Email is not null and right(c.Email, 8) != '@zap.com' and c.email != ''
	and (c.Marketingcontactstatus in('Marketing Contact', 'true')
	or c.EmailOption = 'Opt-In'
	or c.EmailLastUpdatedDatetime is not null
	or c.AcceptsMarketing = 'true'
	)
-- and ppp.Consent is not null and pes.Mkt_Email_Consent = 'SUBSCRIBED' and pes.Mkt_SMS_CanReceiveSMS = 1
)
select distinct t.*
	 , d2c_last.DatePlaced LastPurchaseDate
	 , d2c_last.ItemClassDesc LastPurchaseItem
	 , d2c_first.DatePlaced FirstPurchaseDate
	 , d2c_first.ItemClassDesc FirstPurchaseItem
	 , case when d2c_last.PartProdAccFee != 'No Orders' then d2c_last.OrdersAsc else 0 end NumberOfOrders
	 , coalesce(t.BillingAddress, t.ShippingAddress) Address1
	 , coalesce(t.BillingCity, t.ShippingCity) City
	 , coalesce(t.BillingState, t.ShippingState) State
	 , coalesce(t.BillingZip, t.ShippingZip) Zip
	 , t.CompanyName Company
	 , dpl.LastChecked DataLogLastChecked
from TopLevel t
left join analytics.JHL_D2CCustomerOrderHistory d2c_last on t.PhoneNumberFmt = d2c_last.Phone and d2c_last.OrdersDesc_Phone = 1 and d2c_last.PartProdAccFee != 'No Orders'
left join analytics.JHL_D2CCustomerOrderHistory d2c_first on t.PhoneNumberFmt = d2c_first.Phone and d2c_first.OrdersAsc_Phone = 1 and d2c_first.PartProdAccFee != 'No Orders'
left join DataPushLog dpl on t.Email = dpl.Email
inner join PotentialDuplicates p on t.Email = p.Email
where t.Email != '' --and (dpl.LastChecked <= dateadd(hour, -5.5, getdate()) or dpl.LastChecked is null)
-- and (dpl.LastChecked <= dateadd(hour, -7, getdate()) or dpl.LastChecked is null)
-- and d2c_last.DatePlaced is not null
-- and coalesce(t.Mkt_Email_ConsentTimestamp_email, t.Mkt_Email_ConsentTimestamp_phone) is not null
-- and dpl.LastChecked is null
-- and t.Product is not null
-- order by LastModifiedDate desc, dpl.LastChecked
order by dpl.LastChecked, LastModifiedDate desc
