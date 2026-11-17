export type ForYouBrand = {
  id: string;
  name: string;
  logoDomain: string;
};

/** A card built from one of the user's own open leak findings. */
export type ForYouCard = {
  /** The finding's id; stable, so ignoring a card survives a refresh. */
  id: string;
  title: string;
  subtitle: string;
  actionLabel: string;
  /** The finding's review page. */
  href: string;
  /** Real logo of the merchant involved; empty when the merchant is not recognised. */
  brands: ForYouBrand[];
};
