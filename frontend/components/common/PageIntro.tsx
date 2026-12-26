type PageIntroProps = {
  tag: string;
  title: string;
  description: string;
};

export default function PageIntro({
  tag,
  title,
  description,
}: PageIntroProps) {
  return (
    <div className="page-intro">
      <div className="eyebrow">
        <i /> {tag}
      </div>

      <h1>{title}</h1>
      <p>{description}</p>
    </div>
  );
}
